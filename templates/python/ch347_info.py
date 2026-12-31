"""Inspect a Windows CH347 DLL or one device without initializing any bus."""
import argparse
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--index", type=int, choices=range(32), metavar="0..31")
    target.add_argument("--dll-only", action="store_true", help="do not open USB")
    args = parser.parse_args()
    if sys.platform != "win32":
        parser.error("Windows only")
    sys.dont_write_bytecode = True
    from pyCH347.ch347 import ChipType, get_api

    api = get_api(ChipType.CH347)
    print(f"DLL {api.dll._name}")
    for name in ("CH347StreamI2C_RetACK", "CH347SPI_Write_Ex",
                 "CH347Jtag_WriteReadEx", "CH347Jtag_WriteRead_FastEx"):
        print(f"{name}: {'exported' if hasattr(api.dll, name) else 'absent'}")
    if args.dll_only:
        return

    index = args.index if args.index is not None else 0
    if not api.open_device(index):
        raise OSError(f"CH347OpenDevice({index}) failed")
    try:
        info = api.get_device_info(index)
        if info is None:
            raise OSError(f"CH347GetDeviceInfor({index}) failed")
        chip = api.get_chip_type(index)
        print(f"index={index} chip={chip} mode={info.ChipMode} func={info.FuncType} "
              f"firmware=0x{info.FirewareVer:02X} interface={info.CH347IfNum}")
        print(f"id={info.DeviceID!r} description={info.FuncDescStr!r}")
    finally:
        if not api.close_device(index):
            print(f"CH347CloseDevice({index}) failed", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except (AttributeError, OSError) as exc:
        sys.exit(str(exc))
