# This shell script is for Mac 
cp -r ../TS2068-PICO/docker/* .
docker build . -t tspico
docker run --rm --entrypoint cat tspico /micropython/ports/rp2/build-PICO/firmware.uf2 > ./tspicofirmware.uf2