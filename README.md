# ble-radar

Pomiar odległości przez BLE Channel Sounding na dwóch płytkach nRF54L15-DK (nRF Connect SDK v3.4.1).

- `peripheral/`: reflektor
- `central/`: inicjator, liczy odległość (PS, IFFT, MUSIC) i pokazuje ją na wyświetlaczu OLED

## Wymagania

- 2 x nRF54L15-DK
- Docker (do budowania)
- `nrfutil` z komendą `device` oraz SEGGER J-Link (do flashowania, na hoście)
- wyświetlacz NHD-1.69-160128UBC3 (SSD1333, I2C) podłączony do `central`:

| Wyświetlacz | Pin płytki |
|---|---|
| SCL | P1.11 |
| SDAin i SDAout | P1.12 |
| RES# | P1.10 |

## 1. Obraz Dockera (jednorazowo)

```bash
sudo docker build -t ble-radar-ncs:v3.4.1 docker/
```

Pobiera toolchain i SDK. Gotowy obraz zajmuje ok. 12 GB.

## 2. Budowanie

```bash
sudo ./docker/docker_build.sh peripheral
sudo ./docker/docker_build.sh central
```

## 3. Flashowanie (na hoście)

Numery seryjne płytek:

```bash
nrfutil device list
```

Wgranie i restart:

```bash
nrfutil device program --firmware build_docker/peripheral/peripheral/zephyr/zephyr.hex --serial-number <SN_PERIPHERAL>
nrfutil device program --firmware build_docker/central/central/zephyr/zephyr.hex --serial-number <SN_CENTRAL>
nrfutil device reset --serial-number <SN_PERIPHERAL>
nrfutil device reset --serial-number <SN_CENTRAL>
```
