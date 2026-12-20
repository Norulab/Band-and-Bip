# Atelier • Xiaomi Smart Band 10 and Amazfit Bip

Five free watch faces by Norulab, in two independent native formats. Each displays 24-hour time, day and month. In order from left to right: **Quai 08**, **En marge**, **Magnétique**, **Banquise**, **Ligne de fuite**. These are static illustrations with live time and date fields. No animation.

The files are previews for manual installation. They have been checked in software. Bluetooth transfers, firmware acceptance and physical devices still need testing. These files are not official Xiaomi or Zepp store listings.

## Xiaomi Smart Band 10 standard

[Download the five .face files](https://github.com/Norulab/Band-and-Bip/releases/tag/band10-v0.1.0) · [File checks](band10.json)

![Active and ambient modes on the 212 × 520 display](band10.png)

Only for the standard o66, 212 × 520 screen. Use an already connected Band 10 in Notify for Xiaomi on Android. Keep your existing Mi Fitness pairing. In Watch faces, choose a local file and select the .face matching the design. Keep the phone nearby during the transfer. If prompted to reset or unpair, stop. A built-in watch face can be selected again from the band.

## Amazfit Bip and Bip Lite

[Download the five .bin files](https://github.com/Norulab/Band-and-Bip/releases/tag/bip-v0.1.0) · [File checks](bip.json)

![Reduced-colour designs for 176 × 176 reflective displays](bip.png)

Only for the original Bip and Bip Lite with 176 × 176 display. Do not use on Bip S, U or later models. With the watch already connected in Amazfish, choose Install File and select your .bin. Proceed only if it is identified as a **Watchface**. Alternatively use the Android Gadgetbridge installer with a paired watch.

## Rebuild

Use Python 3 and Pillow 12.3. The included DejaVu fonts have their [own license](licence-chiffres.txt). Source and original artwork are MIT licensed.

Run `python3 bip.py` to build the Bip files, generate previews and verify 21 decoded bitmaps per face. These layouts use the same positions and image sizes as our previous Rivage edition. Each design is redrawn for a five-colour palette.

Run `python3 band10.py` to generate five Xiaomi project directories in band10/. For each one set PROJECT to the absolute path and run the following from the [Band 10 toolkit](https://github.com/utsabfdahal/band10-toolkit/tree/015545f7cacfe8904812da438b950933e3937b9a) checkout with dependencies installed.

    npm run band10 -- validate "$PROJECT"
    npm run band10 -- package "$PROJECT" --target native
    npm run band10 -- inspect "$PROJECT"/dist/*.face
    npm run band10 -- unpack "$PROJECT"/dist/*.face "$PROJECT/unpacked"

Run `python3 check_band.py` here after unpacking. The toolkit may warn about contrast against the black fallback colour. The actual faces use a full-screen image behind the digits. See the previews decoded from the finished binaries. The numeric identifiers are local project IDs, not store registrations.

Each format is checked for 1,440 distinct minute displays and 366 calendar dates per design. Ambient mode on Band 10 uses the same outline numerals across the collection and shows time only.
