"""Convert one spoken formula to MathML."""

import argparse

from .math_formula_typesetting import typeset_spoken_formula


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("formula", help="Например, x в квадрате плюс 1")
    args = parser.parse_args()
    try:
        print(typeset_spoken_formula(args.formula))
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
