# Docker files to generate ```firmware.uf2```

## Contents:

```Dockerfile```: Definition file for Docker

```        src/```

```          mpconfig.h```: MicroPython header, that contains the customized banner (line # 1765)

```          tspico.py```: script to be integrated onto the firmware; will give name to the ```import``` clause on ```main.py```

```          tspico-io.py```: low level routines. 

## **DO NOT SHARE** ```tspico-io.py```


 
## Instructions:

1) On the PC, install Docker Desktop :)
2) Create a folder on your PC, for example D:\WORK, that replicates this structure and files: Dockerfile, the ```src``` folder and the two files inside it
3) open a CMD window on D:\WORK directory, and issue this command:
    ```docker build . -t <tag>. <tag>``` can be any identifier you like, i.e. ```tspico```. This tag will be used lately

4) Docker will build the container and run the instructions on the ```Dockerfile``` script. This may take from a couple minutes up to half an hour or even more, depending on the complexity of the build and the PC configuration (processor, memory, etc). A progress is shown during the process.
5) When this is done, the file ```firmware.uf2``` can be found on ```/micropython/ports/rp2/build-PICO/``` folder. We need to retrieve this file, but by definition Docker isolates the container from the rest of the system. So to retrieve this file, from the command prompt type:
  ```docker run --rm --entrypoint cat <tag> /micropython/ports/rp2/build-RPI_PICO/firmware.uf2 > ./firmware.uf2```
What this rather hacky line does is to show the content of the file inside the container, redirecting the output to a file in our local filesystem.

6) From here, we follow the usual way to update the Pico: connect the USB cable with the BOOTSEL button pressed, and drag and drop the ```firmware.uf2``` from our WORK directory to the Pico "storage" device on the PC, via File Explorer. It power-cycle itself, and we can now use the updated firmware

8) You can periodically run Docker Desktop, and erase all containers, to recclaim disk space. This containers will be rebuilt every time you run the script, so no need to keep those alive.

## What the Docker script does:

If you open Dockerfile with any text file, you'll get a pretty good idea of what's going on. First, this script builds a container with Ubuntu 22.02. Next, installs all the tools needed for development. After that, clone Micropython to a "local" repository inside the container; notice we fetch a specific version (1.20.0) instead of latest. Then, we customize our repository with two files: the script we want to incorporate to the firmware (here named ```tspico.py```) and ```mpconfig.h```, which we've altered on line #1765 to hold a personalized banner, stating the current firmware version, in addition to MicroPython's own version. We finally build the MP cross-compiler first (```mpy-cross```) which in turn is needed to generate the firmware, and finally ```firmware.uf2```, the actual firmware. That's it!

## Final notes:

- Generate the .uf2 is a rather time-consuming process, so we should generate only once the version is set
- Notice we can have our functions library built into the firmware, and also work with the .py file that we modify interactively
- And change the ```import``` clause accordingly, to use either the library in the fw or the one in the .py, and we don't need to generate a new firmware for every change
- When moving the file from .py to firmware, remember to remove all "@micropython-native" function decorator (as this is a native module already). I read somewhere funny things can happen if you don't
- It would be nice to come up with a good name for the backend library; current name (TPI_backend_RC5.py) might've been suitable for development, but for production we should come up with something better. Remember, this is the library our users will have to import functions from, in their own scripts.
