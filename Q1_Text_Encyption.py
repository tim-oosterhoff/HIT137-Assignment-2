"""
Question 1 - Text file encryption/decryption

Reads raw_text.txt, encrypts it using the given rules, writes encrypted_text.txt,
then decrypts it to decrypted_text.txt and checks if it matches the original.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

# -----------------------------------------------------------------------------
# NOTE ABOUT VERIFICATION
#
# These rules choose a shift based on whether a letter is in a–m / n–z (or A–M / N–Z).
# After encrypting, some letters can move across that boundary (for example, 'm' can
# become 'n'). When decrypting, we only see the encrypted letter, so the program may
# end up applying the other rule for that half of the alphabet.
#
# Because of that, some shift values can cause the decrypted text to not perfectly
# match the original, even though the code follows the specification.
# -----------------------------------------------------------------------------


RAW_FILE = Path("raw_text.txt")
ENCRYPTED_FILE = Path("encrypted_text.txt")
DECRYPTED_FILE = Path("decrypted_text.txt")


@dataclass(frozen=True)
class Shifts:
    """Container for the two user-provided shift values."""
    shift1: int
    shift2: int


def prompt_non_negative_int(prompt: str) -> int:
    """
    Prompt repeatedly until a valid non-negative integer is entered.

    Why non-negative?
    The assignment defines shifting "forward/backward by X positions" where X is derived
    from shift values, and typical solutions use non-negative integers.
    """
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
        except ValueError:
            print("Invalid input. Please enter a whole number (e.g., 3).")
            continue

        if value < 0:
            print("Please enter a non-negative whole number (0 or greater).")
            continue

        return value


def get_user_shifts() -> Shifts:
    """Collect and validate shift1 and shift2 from the user."""
    shift1 = prompt_non_negative_int("Enter shift1 (non-negative integer): ")
    shift2 = prompt_non_negative_int("Enter shift2 (non-negative integer): ")
    return Shifts(shift1=shift1, shift2=shift2)


def _shift_alpha_char(ch: str, base: str, shift: int) -> str:
    """
    Shift an alphabetic character within its alphabet (A-Z or a-z) using wrap-around.

    Args:
        ch: The character to shift (must be alphabetic in the correct case).
        base: 'A' for uppercase or 'a' for lowercase.
        shift: Positive for forward shift, negative for backward shift.

    Returns:
        The shifted character.
    """
    offset = ord(ch) - ord(base)
    new_offset = (offset + shift) % 26
    return chr(ord(base) + new_offset)


def encrypt_char(ch: str, shifts: Shifts) -> str:
    """Encrypt a single character based on the assignment rules."""
    s1, s2 = shifts.shift1, shifts.shift2

    if "a" <= ch <= "z":
        idx = ord(ch) - ord("a")
        if idx <= 12:  # a-m
            shift = s1 * s2
        else:          # n-z
            shift = -(s1 + s2)
        return _shift_alpha_char(ch, "a", shift)

    if "A" <= ch <= "Z":
        idx = ord(ch) - ord("A")
        if idx <= 12:  # A-M
            shift = -s1
        else:          # N-Z
            shift = s2 ** 2
        return _shift_alpha_char(ch, "A", shift)

    # All other characters unchanged
    return ch


def decrypt_char(ch: str, shifts: Shifts) -> str:
    """Decrypt a single character by reversing the encryption rules."""
    s1, s2 = shifts.shift1, shifts.shift2

    if "a" <= ch <= "z":
        idx = ord(ch) - ord("a")
        if idx <= 12:  # a-m originally shifted forward by s1*s2 => reverse is backward
            shift = -(s1 * s2)
        else:          # n-z originally shifted backward by s1+s2 => reverse is forward
            shift = (s1 + s2)
        return _shift_alpha_char(ch, "a", shift)

    if "A" <= ch <= "Z":
        idx = ord(ch) - ord("A")
        if idx <= 12:  # A-M originally shifted backward by s1 => reverse is forward
            shift = s1
        else:          # N-Z originally shifted forward by s2^2 => reverse is backward
            shift = -(s2 ** 2)
        return _shift_alpha_char(ch, "A", shift)

    return ch


def encrypt_file(input_path: Path, output_path: Path, shifts: Shifts) -> None:
    """
    Read plaintext from input_path, encrypt, and write to output_path.
    """
    try:
        text = input_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise FileNotFoundError(
            f"Input file not found: {input_path.resolve()}\n"
            f"Make sure '{input_path.name}' is in the same folder as this script, "
            f"or run the script from the folder containing the file."
        )

    encrypted = "".join(encrypt_char(ch, shifts) for ch in text)
    output_path.write_text(encrypted, encoding="utf-8")


def decrypt_file(input_path: Path, output_path: Path, shifts: Shifts) -> None:
    """
    Read ciphertext from input_path, decrypt, and write to output_path.
    """
    try:
        text = input_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise FileNotFoundError(
            f"Encrypted file not found: {input_path.resolve()}\n"
            f"Run encryption first, or ensure '{input_path.name}' exists."
        )

    decrypted = "".join(decrypt_char(ch, shifts) for ch in text)
    output_path.write_text(decrypted, encoding="utf-8")


def verify_decryption(original_path: Path, decrypted_path: Path) -> bool:
    """
    Compare the original and decrypted files (exact match) and print result.

    Returns:
        True if files match, False otherwise.
    """
    try:
        original = original_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        print(f"Verification failed: couldn't find the original file ({original_path.resolve()})")
        return False

    try:
        decrypted = decrypted_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        print(f"Verification failed: couldn't find the decrypted file ({decrypted_path.resolve()})")
        return False

    if original == decrypted:
        print("Verification successful: decrypted text matches the original.")
        return True

    # Helpful debugging info (without dumping full text)
    print("Verification failed: decrypted text does NOT match the original.")
    print(f"Original length : {len(original)} characters")
    print(f"Decrypted length: {len(decrypted)} characters")

    # Find first mismatch (if any) to assist debugging
    min_len = min(len(original), len(decrypted))
    for i in range(min_len):
        if original[i] != decrypted[i]:
            print(f"First mismatch at index {i}:")
            print(f"  original : {repr(original[i])}")
            print(f"  decrypted: {repr(decrypted[i])}")
            break
    else:
        if len(original) != len(decrypted):
            print("Texts are identical up to the shorter length; lengths differ.")
    return False


def main() -> None:
    """Run the full workflow as required by the assignment."""
    shifts = get_user_shifts()

    try:
        encrypt_file(RAW_FILE, ENCRYPTED_FILE, shifts)
        print(f"Encrypted file written to: {ENCRYPTED_FILE.resolve()}")

        decrypt_file(ENCRYPTED_FILE, DECRYPTED_FILE, shifts)
        print(f"Decrypted file written to: {DECRYPTED_FILE.resolve()}")

        verify_decryption(RAW_FILE, DECRYPTED_FILE)

    except Exception as exc:
        # Catch unexpected errors with a clean message for readability.
        print("\nAn error occurred:")
        print(str(exc))


if __name__ == "__main__":
    main()
