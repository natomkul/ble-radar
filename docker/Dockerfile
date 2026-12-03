FROM ghcr.io/nrfconnect/sdk-nrf-toolchain:v3.4.1

WORKDIR /ncs
RUN west init -m https://github.com/nrfconnect/sdk-nrf --mr v3.4.1 \
 && west update --narrow -o=--depth=1 \
 && west zephyr-export

WORKDIR /app
