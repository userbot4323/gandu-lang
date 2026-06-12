"""
🐒 Gandu Language — CLI (Command Line Interface)
Terminal se Gandu code chalata hai.
Usage:
    gandu script.gandu        # Run a file
    gandu                     # Interactive REPL
    gandu --version           # Show version
    gandu --help              # Show help
"""

import sys
import os
import io

# Fix Windows console encoding for emojis
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except Exception:
        pass

from . import __version__, __author__
from .lexer import Lexer
from .parser import Parser
from .interpreter import Interpreter
from .errors import GanduError


BANNER = f"""
🐒 ╔══════════════════════════════════════════════════════╗
   ║         GANDU LANGUAGE v{__version__}                       ║
   ║         Code likh, duniya hila!                      ║
   ║         by {__author__}                             ║
   ╚══════════════════════════════════════════════════════╝
"""

HELP_TEXT = f"""
🐒 Gandu Language v{__version__} — The Desi Programming Language

USAGE:
    gandu <file.gandu>     Run a Gandu source file
    gandu                  Start interactive REPL mode
    gandu --version        Show version info
    gandu --help           Show this help message

EXAMPLES:
    gandu hello.gandu      Run hello.gandu file
    gandu                  Start interactive mode

FILE FORMAT:
    Every .gandu file must:
    1. Start with 'Jai Shree Ram'
    2. Have main block 'shuru kar {{ ... }}'
    3. End with 'Jai Hind'

EXAMPLE CODE:
    Jai Shree Ram

    shuru kar {{
        bol("Namaste Duniya!")
        bhai naam = sun("Tera naam kya hai? ")
        bol("Welcome, " + naam + "!")
    }}

    Jai Hind

DOCUMENTATION: https://gandu-lang.github.io
"""


def run_file(filepath):
    """Run a .gandu file."""
    if not filepath.endswith('.gandu'):
        print("❌ Abe sirf '.gandu' extension wali file chalegi!")
        print("   Example: gandu hello.gandu")
        sys.exit(1)

    if not os.path.exists(filepath):
        print(f"❌ File nahi mili: '{filepath}'")
        print("   Path aur naam check kar bhai!")
        sys.exit(1)

    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            source = f.read()
    except Exception as e:
        print(f"❌ File read error: {e}")
        sys.exit(1)

    execute_source(source, filepath)


def execute_source(source, filename="<stdin>"):
    """Lex, parse, and interpret Gandu source code."""
    try:
        # Tokenize
        lexer = Lexer(source, filename)
        tokens = lexer.tokenize()

        # Parse
        parser = Parser(tokens)
        ast = parser.parse()

        # Interpret
        interpreter = Interpreter()
        print(f"🐒 --- Gandu Code chal raha hai... ---\n")
        interpreter.run(ast)
        print(f"\n🐒 --- Code khatam. Jai Hind! ---")

    except GanduError as e:
        print(f"\n🐒 GANDU ERROR: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n🐒 Ctrl+C? Chal bhai, phir milenge!")
        sys.exit(0)
    except Exception as e:
        print(f"\n🐒 INTERNAL ERROR: {e}")
        print("   Yeh language ki galti hai, teri nahi (shayad).")
        sys.exit(1)


def run_repl():
    """Interactive REPL mode."""
    print(BANNER)
    print("   Interactive mode — Type 'nikal' to exit.\n")

    interpreter = Interpreter()
    buffer = []
    brace_depth = 0

    while True:
        try:
            if brace_depth > 0:
                prompt = "...  "
            else:
                prompt = "🐒 > "

            line = input(prompt)

            if line.strip().lower() == 'nikal':
                print("\n🐒 Chal bhai, phir milenge! Jai Hind!")
                break

            if line.strip().lower() == 'saaf':
                os.system('cls' if os.name == 'nt' else 'clear')
                print(BANNER)
                continue

            if line.strip().lower() == 'madad':
                print(HELP_TEXT)
                continue

            # Track braces for multi-line input
            brace_depth += line.count('{') - line.count('}')
            buffer.append(line)

            if brace_depth <= 0:
                source = '\n'.join(buffer)
                buffer = []
                brace_depth = 0

                if not source.strip():
                    continue

                # Wrap in program structure if not present
                source_lower = source.strip().lower()
                if not source_lower.startswith('jai shree ram'):
                    source = f"Jai Shree Ram\nshuru kar {{\n{source}\n}}\nJai Hind"

                try:
                    lexer = Lexer(source, "<repl>")
                    tokens = lexer.tokenize()
                    parser = Parser(tokens)
                    ast = parser.parse()
                    interpreter.run(ast)
                except GanduError as e:
                    print(f"🐒 ERROR: {e}")
                except Exception as e:
                    print(f"🐒 ERROR: {e}")

        except KeyboardInterrupt:
            print("\n\n🐒 Ctrl+C? Use 'nikal' to exit.")
            buffer = []
            brace_depth = 0
        except EOFError:
            print("\n🐒 Bye bhai! Jai Hind!")
            break


def main():
    """Main entry point for the CLI."""
    args = sys.argv[1:]

    if not args:
        run_repl()
        return

    if args[0] in ('--version', '-v'):
        print(f"🐒 Gandu Language v{__version__}")
        print(f"   by {__author__}")
        return

    if args[0] in ('--help', '-h'):
        print(HELP_TEXT)
        return

    # Run file
    run_file(args[0])


if __name__ == '__main__':
    main()
