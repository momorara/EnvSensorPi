# Third-party notices

## Scope

`LICENSE` applies to the project-authored Python source files and README. It does not grant rights to third-party packages or included media. It does not relicense third-party packages or grant rights to the photo, screenshots, recordings, or specification PDFs in this folder. Confirm separate distribution rights for any media included with a commercial board or software package.

## Direct dependencies and setup tools

These components are separate from the MIT-licensed project code. Their own license terms apply. The list reflects the current source and README; verify the exact versions and copyright notices in any Raspberry Pi OS image or installer you ship.

- **Pygame** (`python3-pygame`): LGPL. If you redistribute or bundle Pygame, include the license for the shipped version and meet its redistribution requirements. Project: https://www.pygame.org/ .
- **smbus2** (`python3-smbus2`): required for MPU6050 I2C access. The driver imports `smbus2` only. The upstream project declares MIT. Project and license: https://github.com/kplindegaard/smbus2 .
- **GPIO Zero** (`python3-gpiozero`): required for the GPIO switch. GPIO Zero is distributed under the BSD 3-Clause License. Include the notice for the installed version if redistributed. Project: https://github.com/gpiozero/gpiozero .
- **Python 3**: the runtime is licensed separately under the Python Software Foundation License. If you distribute the interpreter, include its applicable notices. License: https://docs.python.org/3/license.html .
- **i2c-tools**: used by the setup instructions for diagnostics such as `i2cdetect`; the simulator does not import it at runtime. Its package contains components with their own GPL/LGPL notices. Project: https://www.kernel.org/pub/software/utils/i2c-tools/ .

This notice covers direct dependencies and the explicitly listed setup tool, not their transitive dependencies. For a preinstalled SD-card image or other combined distribution, include the notices required by every package in that image, using the package copyright files (for Debian-based systems, commonly under `/usr/share/doc/<package>/copyright`).
