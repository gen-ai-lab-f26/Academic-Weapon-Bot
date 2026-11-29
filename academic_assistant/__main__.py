"""Small executable entry point; graphical onboarding comes next."""
import argparse
import json
from .profile import USES, GOALS, STYLES, save_profile, load_profile
from .workflow import plan_request

def choose(prompt, options, maximum):
    print("\n" + prompt)
    for index, option in enumerate(options, 1):
        print(f"  {index}. {option}")
    while True:
        try:
            raw = input(f"Choose 1–{maximum} option(s), separated by commas: ")
            indexes = [int(part.strip()) - 1 for part in raw.split(",")]
            if not 1 <= len(indexes) <= maximum or len(set(indexes)) != len(indexes) or any(i < 0 or i >= len(options) for i in indexes):
                raise ValueError
            return [options[i] for i in indexes]
        except ValueError:
            print("Please choose valid numbers without repeats.")

def main():
    parser = argparse.ArgumentParser(description="Academic Weapon foundation")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("setup")
    commands.add_parser("profile")
    plan = commands.add_parser("plan")
    plan.add_argument("question")
    args = parser.parse_args()
    try:
        if args.command == "setup":
            uses = choose("What should I help you with most?", USES, 2)
            goals = choose("What are your goals this semester?", GOALS, len(GOALS))
            style = choose("How do you currently study best?", STYLES, 1)[0]
            save_profile(uses, goals, style)
            print("\nPreferences saved on this computer. Run setup again to change them.")
        elif args.command == "profile":
            print(json.dumps(load_profile(), indent=2))
        else:
            print(json.dumps(plan_request(args.question), indent=2))
    except (ValueError, OSError) as error:
        parser.exit(1, str(error) + "\n")
    except (EOFError, KeyboardInterrupt):
        parser.exit(1, "\nSetup cancelled; incomplete answers were not saved.\n")

if __name__ == "__main__":
    main()
