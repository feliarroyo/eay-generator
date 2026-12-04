PLAYER_SYMBOL = "<PLAYER>"
PLAYER_SYMBOL_F4 = "{{PLAYER}}"
BLANK_SYMBOL = "<BLANK>"
BLANK_SYMBOL_F4 = "{{BLANK}}"

# Used for file name validations
RESERVED_NAMES = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *(f"COM{i}" for i in range(10)),
    *(f"LPT{i}" for i in range(10)),
    "COM¹",
    "COM²",
    "COM³",
    "LPT¹",
    "LPT²",
    "LPT³"
}

INVALID_CHARS = {"\\", "/", ":", "*", "?", '"', "<", ">", "|"} | {chr(i) for i in range(32)}
