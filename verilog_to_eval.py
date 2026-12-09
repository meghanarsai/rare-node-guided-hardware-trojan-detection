import re
import os
import sys

# -------------------------------------------------
# Supported primitive gates
# -------------------------------------------------

GATE_MAP = {
    "and": "&",
    "or": "|",
    "nand": "NAND",
    "nor": "NOR",
    "xor": "^",
    "xnor": "XNOR",
    "not": "NOT",
    "buf": "BUF"
}


# -------------------------------------------------
# Parse Verilog
# -------------------------------------------------

def parse_verilog(filename):

    with open(filename, "r") as f:
        text = f.read()

    # remove comments
    text = re.sub(r"//.*", "", text)

    # -----------------------------
    # Inputs
    # -----------------------------

    inputs = []

    for m in re.finditer(r'input\s+(.*?);', text, re.S):

        block = m.group(1)

        inputs += re.findall(r'[A-Za-z]\w*', block)

    # -----------------------------
    # Outputs
    # -----------------------------

    outputs = []

    for m in re.finditer(r'output\s+(.*?);', text, re.S):

        block = m.group(1)

        outputs += re.findall(r'[A-Za-z]\w*', block)

    # -----------------------------
    # Wires
    # -----------------------------

    wires = []

    for m in re.finditer(r'wire\s+(.*?);', text, re.S):

        block = m.group(1)

        wires += re.findall(r'[A-Za-z]\w*', block)

    # remove duplicates

    inputs = list(dict.fromkeys(inputs))
    outputs = list(dict.fromkeys(outputs))
    wires = list(dict.fromkeys(wires))

    # -----------------------------
    # Gates
    # -----------------------------

    gates = []

    gate_pattern = re.compile(

        r'(and|or|nand|nor|xor|xnor|not|buf)\s+'
        r'([A-Za-z0-9_]+)\s*'
        r'\((.*?)\)\s*;',

        re.I | re.S

    )

    for gate_type, inst, pin_text in gate_pattern.findall(text):

        pins = [

            x.strip()

            for x in pin_text.split(",")

        ]

        out = pins[0]

        ins = pins[1:]

        gates.append(

            {

                "type": gate_type.lower(),

                "out": out,

                "in": ins

            }

        )

    return inputs, outputs, wires, gates


# -------------------------------------------------
# Select input datatype
# -------------------------------------------------

def get_input_type(num_inputs):

    if num_inputs <= 8:
        return "uint8_t"

    elif num_inputs <= 16:
        return "uint16_t"

    elif num_inputs <= 32:
        return "uint32_t"

    else:
        return "uint64_t"


# -------------------------------------------------
# Begin eval function
# -------------------------------------------------

def begin_eval(module_name,
               inputs,
               outputs,
               wires):

    dtype = get_input_type(len(inputs))

    code = []

    code.append('#include "hal.h"\n')
    code.append('#include "simpleserial.h"\n\n')

    code.append(

        f"uint8_t {module_name}_eval({dtype} in)\n{{\n\n"

    )

    # -----------------------------
    # Inputs
    # -----------------------------

    code.append("    uint8_t ")

    code.append(", ".join(inputs))

    code.append(";      // Primary inputs\n\n")

    # -----------------------------
    # Internal wires
    # -----------------------------

    if len(wires):

        code.append("    uint8_t ")

        code.append(", ".join(wires))

        code.append(";      // Internal wires\n\n")

    # -----------------------------
    # Outputs
    # -----------------------------

    code.append("    uint8_t ")

    code.append(", ".join(outputs))

    code.append(";      // Outputs\n\n")

    # -----------------------------
    # Input unpacking
    # -----------------------------

    for i, inp in enumerate(inputs):

        shift = len(inputs) - 1 - i

        code.append(

            f"    {inp} = (in >> {shift}) & 1;\n"

        )

    code.append("\n")

    return code


    # -------------------------------------------------
# Generate gate equations
# -------------------------------------------------

def emit_gates(code, gates):

    for g in gates:

        out = g["out"]
        ins = g["in"]
        typ = g["type"]

        if typ == "and":
            expr = " & ".join(ins)

        elif typ == "or":
            expr = " | ".join(ins)

        elif typ == "nand":
            expr = "!(" + " & ".join(ins) + ")"

        elif typ == "nor":
            expr = "!(" + " | ".join(ins) + ")"

        elif typ == "xor":
            expr = " ^ ".join(ins)

        elif typ == "xnor":
            expr = "!(" + " ^ ".join(ins) + ")"

        elif typ == "not":
            expr = "!" + ins[0]

        elif typ == "buf":
            expr = ins[0]

        else:
            continue

        code.append(f"    {out} = {expr};\n")

    code.append("\n")


# -------------------------------------------------
# Pack outputs
# -------------------------------------------------

def emit_return(code, outputs):

    code.append("    return ")

    for i, out in enumerate(outputs):

        shift = len(outputs) - 1 - i

        if i != len(outputs) - 1:
            code.append(f"({out} << {shift}) |\n           ")
        else:
            code.append(f"({out} << {shift});\n")

    code.append("}\n")


# -------------------------------------------------
# Convert Verilog -> C
# -------------------------------------------------

def convert(verilog_file):

    module = os.path.basename(verilog_file).replace(".v", "")

    inputs, outputs, wires, gates = parse_verilog(verilog_file)

    code = begin_eval(
        module,
        inputs,
        outputs,
        wires
    )

    emit_gates(code, gates)

    emit_return(code, outputs)

    os.makedirs("eval_c", exist_ok=True)

    outfile = os.path.join(
        "eval_c",
        module + "_eval.c"
    )

    with open(outfile, "w") as f:
        f.write("".join(code))

    print("Generated :", outfile)
    print("Inputs    :", len(inputs))
    print("Outputs   :", len(outputs))
    print("Gates     :", len(gates))


# -------------------------------------------------
# Main
# -------------------------------------------------

if __name__ == "__main__":

    if len(sys.argv) != 2:

        print("Usage:")
        print("python verilog_to_eval.py benchmarks/c17.v")
        sys.exit()

    convert(sys.argv[1])