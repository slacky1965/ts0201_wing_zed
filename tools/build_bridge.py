#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_bridge.py — сборка "bridge" OTA-файла для первичного обновления
стоковой прошивки Tuya TS0201 (Wing, TLSR8258, флеш 512K) на нашу
кастомную прошивку через обычный Zigbee OTA (zigbee2mqtt).

===========================================================================
ИСТОЧНИК МЕТОДА / ОРИГИНАЛЬНЫЙ ПРОЕКТ:
    https://github.com/amlif/zth05-tuya-ota-bridge
    (автор: amlif, лицензия MIT — см. LICENSE-ZigbeeTLc в его репозитории)

Идея "bridge"-файла, layout payload и обход бага адресации boot-рекорда
взяты из того проекта. Скрипт переписан с нуля под наш проект
ts0201_wing_zed: вместо прошивки ZigbeeTLc используется наша, свои
проверки/комментарии. Оригинальный код amlif не копировался построчно.
===========================================================================

ПОЧЕМУ ОБЫЧНЫЙ OTA НЕ РАБОТАЕТ НА СТОКЕ (наши заметки, doc_local/):

  1. Стоковый app принимает OTA-образ и пишет его линейно с 0x4D000,
     затем пишет boot-рекорд {src+1, src, 1} на адрес 0xF000 и ребутится.
  2. Бутлоадер (boot0) ищет рекорд по 0xF7000 -> на 512K-флеше это
     физически 0x77000. Там рекорда нет (лежит factory-байт 0x60)
     -> boot0 считает "обновления нет" -> грузится старая прошивка.
     Z2M при этом отчитывается об успехе трансфера.

ОБХОД (идея amlif): сделать payload достаточно длинным (0x2F000), чтобы
ОН САМ дотянул до 0x77000, и положить искомый рекорд внутрь payload.
Остальное — формат, который boot0 умеет применять:

  Адрес (физ.)     Содержимое
  ----------------  ------------------------------------------------------
  0x4D000           первые 0xFF байт нашего .bin (префикс: byte6 = 5D 02
                    проходит проверку стокового app; byte8 = 0x4B будет
                    затёрт app'ом в 0xFF — это безвредно, см. ниже)
  0x4D0FF           LZMA-контейнер: "LZMA" 00 00 5D 02, meta(u32), ulen(u32)
  0x4D10F           LZMA-alone поток (props 5D, dict 16K, usize = FF*8)
                    ... обязан закончиться ДО 0x66000 (NV-зона!)
  0x77000           boot-рекорд {0x4D100, 0x4D0FF, 1} — boot0 читает его
                    как 0xF7000. Первый байт рекорда 0x00 пишется поверх
                    factory-байта 0x60 (запись может только чистить биты)
  последние 4 байта  ~crc32 (xcrc32, init 0xFFFFFFFF) over payload[:-4]

  Payload = ровно 0x2F000 байт (КРИТИЧНО: от размера зависит erase-диапазон
  стокового app — 64K-блоки 0x40000..0x6FFFF; сектор MAC 0x76000 и NV
  0x72000/0x74000/0x78000/0x7A000 НЕ стираются, пэддинг 0xFF их не меняет;
  NV в 0x66000-0x6FFFF стирается -> после обновления нужен rejoin).

Почему смещение контейнера именно 0x4D0FF: стоковый app при приёме
первого блока затирает byte+8 образа в 0xFF (SDK ota.c:1076). Контейнер
на +0xFF выносит свои поля meta/ulen за пределы этой зоны, а byte6-7
(проверка 5D 02) остаётся в префиксе и не затрагивается.

Проверки стокового app (по OTA_SUMMARY.md): byte+6..+7 == 5D 02 и CRC
трейлера. CRC считается по ПРИНЯТЫМ данным до затирания +8 -> наш трейлер
(собранный по исходным байтам) проходит. Это подтверждено реальным
трансфером (дамп ts0201_wing_512_OTA_from_Oleg.bin).

Использование:
    python3 tools/build_bridge.py <firmware.bin> [-o out.zigbee] [-v VER]
                                  [-s "header string"]

Пример:
    python3 tools/build_bridge.py bin/ts0201_wing_zed_last_version.bin
"""

import argparse
import binascii
import hashlib
import lzma
import os
import struct
import sys

# --- layout (см. таблицу выше) --------------------------------------------
BASE        = 0x4D000      # куда стоковый app пишет OTA-образ
SRC         = 0x4D0FF      # старт LZMA-контейнера = staging base в рекорде
                          # (низкий байт 0xFF также оставляет первый байт
                          #  рекорда = 0x00 -> запись поверх 0x60 безопасна)
PAYLOAD     = 0x2F000      # размер payload (задаёт erase-диапазон app!)
RECORD_ADDR = 0x77000      # физ. адрес рекорда (boot0 читает 0xF7000)
NV_LIMIT    = 0x66000      # поток LZMA обязан закончиться ДО этой адреса
DICT_SIZE   = 16384        # статический LZMA-буфер бутлоадера (16K)
FW_MAX      = 0x3D000      # распакованный образ на 0x10000 не должен
                           # дотянуться до staging (0x4D000)

# --- OTA-заголовок (должен совпадать с атрибутами стокового устройства) ---
MFR_ID      = 0x1141       # Manufacturer ID стока (Wing)
IMG_TYPE    = 0xD3A3       # Image Type стока
FILE_VER    = 0x1111114b   # должен быть > стокового 0x44, чтобы Z2M предложил
HDR_STRING  = "Tuya to Slacky-DIY OTA"

OTA_MAGIC   = b"\x5d\x02"
TLNK_MAGIC  = b"KNLT"      # +8 нашего raw-образа (0x4B 'K' в первом байте)


def crc_trailer(data: bytes) -> bytes:
    """XCRC32: reflected CRC32, init 0xFFFFFFFF, без финальной инверсии.
    Эквивалент binascii.crc32(x) ^ 0xFFFFFFFF (см. OTA_SUMMARY.md §1)."""
    return struct.pack("<I", binascii.crc32(data) ^ 0xFFFFFFFF)


def build_payload(fw: bytes) -> bytes:
    if len(fw) > FW_MAX:
        sys.exit(f"ОШИБКА: прошивка {len(fw)} байт больше лимита {FW_MAX} — "
                 f"не поместится на 0x10000 рядом со staging")
    if fw[6:8] != OTA_MAGIC:
        sys.exit(f"ОШИБКА: byte+6..+7 = {fw[6:8].hex()} != 5D 02 — "
                 f"стоковый app отклонит образ (INVALID_IMAGE)")
    if fw[8:12] != TLNK_MAGIC:
        sys.exit(f"ОШИБКА: byte+8..+11 = {fw[8:12].hex()} != KNLT — "
                 f"boot0 (state0) отклонит распакованный образ")

    # LZMA-alone: заголовок формируется сам (props 5D, dict 16K,
    # usize = FF*8 + EOS-marker) — байт-в-байт как в проводном тесте
    # (doc_local/little_ota_staging_lzma.bin) и в Tuya-эталоне.
    filters = [{
        "id": lzma.FILTER_LZMA1,
        "dict_size": DICT_SIZE,
        "preset": 9 | lzma.PRESET_EXTREME,
        "nice_len": 273,
        "mf": lzma.MF_BT4,
        "depth": 0,
    }]
    stream = lzma.compress(fw, format=lzma.FORMAT_ALONE, filters=filters)

    end = SRC + 16 + len(stream)          # адрес конца потока во флеше
    if end >= NV_LIMIT:
        sys.exit(f"ОШИБКА: LZMA-поток кончается на {end:#x} >= {NV_LIMIT:#x} "
                 f"(NV-зона). Поток {len(stream)} байт, лимит "
                 f"{NV_LIMIT - SRC - 16} байт. Сожмите прошивку сильнее "
                 f"или уберите данные.")

    pay = bytearray(b"\xFF" * PAYLOAD)

    # 1) префикс: первые 0xFF байт raw-прошивки
    #    (byte6=5D 02 для app-проверки; byte8 будет затёрт в 0xFF —
    #     безвредно, boot0 читает с 0x4D0FF)
    pay[0:0xFF] = fw[0:0xFF]

    # 2) LZMA-контейнер на 0x4D0FF
    o = SRC - BASE
    container = (b"LZMA" + b"\x00\x00\x5d\x02"
                 + struct.pack("<I", len(fw))    # meta  (в Tuya-эталоне == ulen)
                 + struct.pack("<I", len(fw)))    # ulen (unpacked size)
    pay[o:o + 16] = container
    pay[o + 16:o + 16 + len(stream)] = stream

    # 3) boot-рекорд на 0x77000: {SRC+1, SRC, state=1}
    #    валидация boot0: rec[+0] == rec[+4] + rec[+8]
    ro = RECORD_ADDR - BASE
    pay[ro:ro + 9] = struct.pack("<II", SRC + 1, SRC) + b"\x01"

    # 4) CRC-трейлер (последние 4 байта payload = 0x7BFFC, сектор пуст)
    pay[-4:] = crc_trailer(bytes(pay[:-4]))

    print(f"  raw прошивка : {len(fw)} байт ({len(fw):#x})")
    print(f"  LZMA поток   : {len(stream)} байт, конец {end:#x} "
          f"(запас до NV {NV_LIMIT - end} байт)")
    print(f"  payload      : {PAYLOAD:#x} байт, рекорд @{RECORD_ADDR:#x}, "
          f"CRC @{BASE + PAYLOAD - 4:#x}")
    return bytes(pay)


def build_ota_header(payload: bytes, version: int, title: str) -> bytes:
    total = 56 + 6 + len(payload)
    head = struct.pack(
        "<I5HIH32sI",
        0x0BEEF11E,        # UpgradeFileIdentifier
        0x0100,            # HeaderVersion
        56,                # HeaderLength
        0,                 # HeaderFieldControl
        MFR_ID,            # ManufacturerCode
        IMG_TYPE,          # ImageType
        version,           # FileVersion
        2,                 # StackVersion
        title.encode()[:31].ljust(32, b"\x00"),
        total,             # TotalImageSize
    )
    head += struct.pack("<HI", 0, len(payload))   # субэлемент: tag 0 (raw)
    return head + payload


def verify(blob: bytes, fw: bytes) -> None:
    """Разбор собранного файла + полный roundtrip распаковки."""
    assert blob[:4] == b"\x1e\xf1\xee\x0b", "не OTA-заголовок"
    total = struct.unpack("<I", blob[52:56])[0]
    assert total == len(blob), f"TotalImageSize {total} != {len(blob)}"
    payload = blob[62:]
    assert len(payload) == PAYLOAD, "размер payload"

    # CRC трейлера
    got = struct.unpack("<I", payload[-4:])[0]
    want = binascii.crc32(payload[:-4]) ^ 0xFFFFFFFF
    assert got == want, f"CRC {got:#010x} != {want:#010x}"

    # рекорд
    ro = RECORD_ADDR - BASE
    rec = payload[ro:ro + 9]
    src0, src1 = struct.unpack("<II", rec[:8])
    assert rec[8] == 1 and src1 == SRC and src0 == SRC + 1, "рекорд битый"

    # контейнер + roundtrip LZMA
    o = SRC - BASE
    assert payload[o:o + 4] == b"LZMA", "нет магии LZMA"
    meta, ulen = struct.unpack("<II", payload[o + 8:o + 16])
    assert meta == ulen == len(fw), f"meta/ulen {meta:#x}/{ulen:#x}"
    dec = lzma.decompress(bytes(payload[o + 16:]), format=lzma.FORMAT_ALONE)
    assert dec == fw, "распакованный образ != исходному"
    print("  verify       : CRC OK, рекорд OK, LZMA roundtrip OK")


def main():
    ap = argparse.ArgumentParser(
        description="Сборка bridge OTA (сток Tuya -> наша прошивка), "
                    "метод: github.com/amlif/zth05-tuya-ota-bridge (MIT)")
    ap.add_argument("input", help="наш raw .bin (TLNK, 5D 02 на +6)")
    ap.add_argument("-o", "--output", help="выходной .zigbee")
    ap.add_argument("-v", "--version", type=lambda x: int(x, 0),
                    default=FILE_VER, help=f"FileVersion (default {FILE_VER:#x})")
    ap.add_argument("-t", "--title",
                    help="стем имени выходного файла (аналог -t в "
                         "zigbee_ota.py); по умолчанию — имя входного файла")
    ap.add_argument("-s", "--string", default=HDR_STRING,
                    help="OTA_Header_String (<=31 символа)")
    args = ap.parse_args()

    with open(args.input, "rb") as f:
        fw = f.read()

    print(f"Сборка bridge OTA из {os.path.basename(args.input)}:")
    payload = build_payload(fw)
    blob = build_ota_header(payload, args.version, args.string)
    verify(blob, fw)

    out = args.output
    if not out:
        stem = args.title or os.path.splitext(os.path.basename(args.input))[0]
        out = os.path.join(os.path.dirname(args.input) or ".",
                           f"{MFR_ID:04x}-{IMG_TYPE:04x}-"
                           f"{args.version:08x}-{stem}.zigbee")
    with open(out, "wb") as f:
        f.write(blob)

    print(f"  файл         : {out}")
    print(f"  size/sha256  : {len(blob)} / "
          f"{hashlib.sha256(blob).hexdigest()}")
    print("\nДальше: положить .zigbee + index.json в Z2M (см. README "
          "amlif, шаг 5), после 100% — Permit Join, устройство "
          "переустановится и переприсоединится.")


if __name__ == "__main__":
    main()
