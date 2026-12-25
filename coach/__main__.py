"""The front door. It loads only the part a command needs, so a broken part can't stop the others."""
import argparse
import sys
from importlib import import_module

COMMANDS = {  # command: (the part that runs it, what it does)
    "record": ("recorder", "start the recorder and leave it running"),
    "collect": ("collector", "bring in a product's own log"),
    "study": ("study", "105B looks at an app once and writes its card"),
    "card": ("study", "show an app's card"),
    "tasks": ("tasks", "Prism matches each call to a task on the app's card"),
    "waste": ("waste", "find calls that could have cost less"),
    "advice": ("advice", "105B writes a few simple tips to save money"),
    "forecast": ("forecast", "estimate what the next 7 days will cost"),
    "logs": ("timeline", "show API calls and app activity together"),
    "data": ("page_data", "everything the web page needs, as JSON"),
    "ask": ("spending", "ask sarvam-105b and record the cost"),
    "report": ("spending", "show costs and repeats"),
}


def main():
    listing = "\n".join(f"  {name:8} {about}" for name, (_, about) in COMMANDS.items())
    front = argparse.ArgumentParser(prog="coach", formatter_class=argparse.RawDescriptionHelpFormatter,
                                    description=f"commands:\n{listing}")
    front.add_argument("command", choices=COMMANDS, metavar="command")
    name = front.parse_args(sys.argv[1:2]).command
    part, about = COMMANDS[name]
    run = getattr(import_module(f"coach.{part}.command"), name)
    run(argparse.ArgumentParser(prog=f"coach {name}", description=about), sys.argv[2:])


if __name__ == "__main__":
    main()
