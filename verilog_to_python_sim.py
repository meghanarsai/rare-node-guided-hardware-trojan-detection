import re
import sys

GATE_MAP = {
    "and":  lambda args: " & ".join(args),
    "or":   lambda args: " | ".join(args),

    "nand": lambda args: f"int(not({' & '.join(args)}))",
    "nor":  lambda args: f"int(not({' | '.join(args)}))",

    "not":  lambda args: f"int(not({args[0]}))",

    "buf":  lambda args: args[0],

    "xor":  lambda args: " ^ ".join(args),

    "xnor": lambda args: f"int(not({' ^ '.join(args)}))",
}


def parse_verilog(filename):

    with open(filename, "r") as f:
        text = f.read()

    # -------------------------
    # Inputs
    # -------------------------

    input_block = re.search(
        r'input\s+(.*?);',
        text,
        re.S
    )

    inputs = []

    if input_block:

        inputs = [
            x.strip()
            for x in input_block.group(1)
            .replace("\n", " ")
            .split(",")
            if x.strip()
        ]

    # -------------------------
    # Outputs
    # -------------------------

    output_block = re.search(
        r'output\s+(.*?);',
        text,
        re.S
    )

    outputs = []

    if output_block:

        outputs = [
            x.strip()
            for x in output_block.group(1)
            .replace("\n", " ")
            .split(",")
            if x.strip()
        ]

    # -------------------------
    # Gates
    # -------------------------

    gates = []

    gate_regex = re.compile(
        r'(\w+)\s+\w+\s*\((.*?)\);',
        re.S
    )

    for gate_type, pin_text in gate_regex.findall(text):

        gate_type = gate_type.lower()

        if gate_type not in GATE_MAP:
            continue

        pins = [
            x.strip()
            for x in pin_text.split(",")
        ]

        output = pins[0]
        inputs_g = pins[1:]

        gates.append(
            (
                output,
                gate_type,
                inputs_g
            )
        )

    return inputs, outputs, gates


def generate_python(
        module_name,
        inputs,
        outputs,
        gates
):

    py = []

    py.append(
f'''
# Auto generated simulator
# Source : {module_name}.v

def {module_name}_sim(in_val):

'''
    )

    # -------------------------
    # Inputs
    # -------------------------

    py.append("    # Inputs\n")

    for i, name in enumerate(inputs):

        shift = len(inputs) - 1 - i

        py.append(
            f"    {name} = (in_val >> {shift}) & 1\n"
        )

    py.append("\n    # Internal nodes\n")

    # -------------------------
    # Gates
    # -------------------------

    for out, gate, args in gates:

        expr = GATE_MAP[gate](args)

        py.append(
            f"    {out} = {expr}\n"
        )

    # -------------------------
    # Outputs
    # -------------------------

    py.append(
"""
    output = (
"""
    )

    for i, out in enumerate(outputs):

        shift = len(outputs) - 1 - i

        py.append(
            f"        ({out} << {shift}) |\n"
        )

    py.append(
"""
        0
    )

"""
    )

    # -------------------------
    # Node dictionary
    # -------------------------

    py.append(
"""
    nodes = {

"""
    )

    all_nodes = []

    for out, _, _ in gates:

        if out not in all_nodes:
            all_nodes.append(out)

    for node in all_nodes:

        py.append(
            f'        "{node}": {node},\n'
        )

    py.append(
"""
    }

    return output, nodes

"""
    )

    return "".join(py)


def convert(verilog_file):

    name = (
        verilog_file
        .split("/")[-1]
        .replace(".v", "")
    )

    inputs, outputs, gates = parse_verilog(
        verilog_file
    )

    code = generate_python(
        name,
        inputs,
        outputs,
        gates
    )

    import os

    out_dir = "sim_files"

    os.makedirs(out_dir, exist_ok=True)

    out_file = os.path.join(
        out_dir,
        name + "_sim.py"
    )

    with open(out_file, "w") as f:
        f.write(code)

    print("Generated:", out_file)
    print("Inputs :", len(inputs))
    print("Outputs:", len(outputs))
    print("Gates  :", len(gates))


if __name__ == "__main__":

    if len(sys.argv) < 2:

        print(
            "Usage: python verilog_to_python_sim.py benchmarks/c1908.v"
        )
        exit()

    convert(sys.argv[1])