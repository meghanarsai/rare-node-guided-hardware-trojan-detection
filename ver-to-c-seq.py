import os
import re
import sys


GATES = {
    "and",
    "or",
    "nand",
    "nor",
    "xor",
    "xnor",
    "not",
    "buf",
}


# ============================================================
# Utility
# ============================================================

def unique(items):
    return list(dict.fromkeys(items))


def remove_comments(text):

    # Remove /* ... */ comments first
    text = re.sub(
        r"/\*.*?\*/",
        "",
        text,
        flags=re.S
    )

    # Remove // comments
    text = re.sub(
        r"//.*",
        "",
        text
    )

    return text


def is_power_pin(name):

    return name.upper() in {
        "VDD",
        "VSS",
        "VCC",
        "GND",
        "GROUND",
    }


def is_identifier(name):

    return bool(
        re.fullmatch(
            r"[A-Za-z_]\w*",
            name
        )
    )


# ============================================================
# Parse modules
# ============================================================

def parse_modules(text):

    pattern = re.compile(
        r"\bmodule\s+"
        r"([A-Za-z_]\w*)"
        r"\s*"
        r"\((.*?)\)"
        r"\s*;"
        r"(.*?)"
        r"\bendmodule\b",
        re.I | re.S
    )

    modules = []

    for m in pattern.finditer(text):

        modules.append({
            "name": m.group(1),
            "ports": m.group(2),
            "body": m.group(3),
        })

    return modules


# ============================================================
# Find top module
# ============================================================

def find_top_module(modules, filename):

    basename = os.path.splitext(
        os.path.basename(filename)
    )[0]

    # --------------------------------------------------------
    # 1. Prefer module matching filename
    # --------------------------------------------------------

    for module in modules:

        if module["name"].lower() == basename.lower():

            return module

    # --------------------------------------------------------
    # 2. Find modules instantiated by other modules
    # --------------------------------------------------------

    instantiated = set()

    for parent in modules:

        body = parent["body"]

        for child in modules:

            if parent["name"] == child["name"]:
                continue

            pattern = (
                r"\b"
                + re.escape(child["name"])
                + r"\s+"
            )

            if re.search(
                pattern,
                body
            ):

                instantiated.add(
                    child["name"]
                )

    # --------------------------------------------------------
    # 3. Top module = module nobody instantiates
    # --------------------------------------------------------

    roots = [
        m
        for m in modules
        if m["name"] not in instantiated
    ]

    if len(roots) == 1:

        return roots[0]

    # --------------------------------------------------------
    # 4. Prefer non-DFF module
    # --------------------------------------------------------

    non_dff_roots = [
        m
        for m in roots
        if m["name"].lower() != "dff"
    ]

    if non_dff_roots:

        return non_dff_roots[-1]

    if roots:

        return roots[-1]

    return modules[-1]


# ============================================================
# Parse declarations
# ============================================================

def parse_declarations(body, keyword):

    names = []

    pattern = re.compile(
        r"\b"
        + re.escape(keyword)
        + r"\b"
        r"\s+"
        r"([^;]+);",
        re.I
    )

    for m in pattern.finditer(body):

        block = m.group(1)

        # Remove vector ranges
        block = re.sub(
            r"\[[^\]]+\]",
            "",
            block
        )

        # Remove declaration modifiers
        block = re.sub(
            r"\b"
            r"(wire|reg|logic|signed|unsigned|"
            r"integer|tri|trireg)"
            r"\b",
            "",
            block,
            flags=re.I
        )

        # Split comma-separated names
        for part in block.split(","):

            part = part.strip()

            if not part:
                continue

            ids = re.findall(
                r"[A-Za-z_]\w*",
                part
            )

            if ids:

                names.append(
                    ids[-1]
                )

    return unique(names)


# ============================================================
# Parse primitive gates
# ============================================================

def parse_gates(body):

    gates = []

    pattern = re.compile(
        r"\b"
        r"(and|or|nand|nor|xor|xnor|not|buf)"
        r"\s+"
        r"[A-Za-z_]\w*"
        r"\s*"
        r"\((.*?)\)"
        r"\s*;",
        re.I | re.S
    )

    for m in pattern.finditer(body):

        gate_type = m.group(1).lower()

        pin_text = m.group(2)

        pins = [
            x.strip()
            for x in pin_text.split(",")
            if x.strip()
        ]

        if len(pins) < 2:
            continue

        output = pins[0]

        inputs = pins[1:]

        gates.append({
            "type": gate_type,
            "out": output,
            "in": inputs,
        })

    return gates


# ============================================================
# Parse DFFs
# ============================================================

def parse_dffs(body):

    dffs = []

    pattern = re.compile(
        r"\bdff\s+"
        r"[A-Za-z_]\w*"
        r"\s*"
        r"\((.*?)\)"
        r"\s*;",
        re.I | re.S
    )

    for m in pattern.finditer(body):

        pins = [
            x.strip()
            for x in m.group(1).split(",")
            if x.strip()
        ]

        if len(pins) != 3:

            raise RuntimeError(
                "\nUnsupported DFF instance:\n"
                + m.group(0)
                + "\n\n"
                "Expected:\n"
                "    dff INSTANCE(CK,Q,D);\n"
            )

        dffs.append({
            "clock": pins[0],
            "q": pins[1],
            "d": pins[2],
        })

    return dffs


# ============================================================
# Parse complete Verilog
# ============================================================

def parse_verilog(filename):

    with open(
        filename,
        "r",
        encoding="utf-8"
    ) as f:

        text = f.read()

    text = remove_comments(text)

    modules = parse_modules(text)

    if not modules:

        raise RuntimeError(
            "No Verilog modules found."
        )

    top = find_top_module(
        modules,
        filename
    )

    body = top["body"]

    # --------------------------------------------------------
    # Parse declarations
    # --------------------------------------------------------

    declared_inputs = parse_declarations(
        body,
        "input"
    )

    outputs = parse_declarations(
        body,
        "output"
    )

    wires = parse_declarations(
        body,
        "wire"
    )

    gates = parse_gates(
        body
    )

    dffs = parse_dffs(
        body
    )

    # --------------------------------------------------------
    # Remove power pins
    # --------------------------------------------------------

    declared_inputs = [
        x
        for x in declared_inputs
        if not is_power_pin(x)
    ]

    # --------------------------------------------------------
    # Detect clock signals
    # --------------------------------------------------------

    clocks = []

    for dff in dffs:

        clock = dff["clock"]

        if clock not in clocks:

            clocks.append(
                clock
            )

    # --------------------------------------------------------
    # IMPORTANT:
    #
    # Preserve the ORIGINAL Verilog input declaration order.
    #
    # Do NOT do:
    #
    #     clocks + inputs
    #
    # because that changes the external input encoding.
    # --------------------------------------------------------

    input_order = list(
        declared_inputs
    )

    # --------------------------------------------------------
    # Data inputs = all non-clock inputs
    # --------------------------------------------------------

    data_inputs = [
        x
        for x in input_order
        if x not in clocks
    ]

    return {
        "module": top["name"],

        # Original Verilog input order
        "input_order": input_order,

        # Non-clock inputs
        "inputs": data_inputs,

        # Clock inputs
        "clocks": clocks,

        "outputs": outputs,

        "wires": wires,

        "gates": gates,

        "dffs": dffs,
    }


# ============================================================
# Gate statistics
# ============================================================

def gate_statistics(gates):

    stats = {
        "not": 0,
        "and": 0,
        "nand": 0,
        "or": 0,
        "nor": 0,
        "xor": 0,
        "xnor": 0,
        "buf": 0,
    }

    for gate in gates:

        typ = gate["type"].lower()

        if typ in stats:

            stats[typ] += 1

    return stats


# ============================================================
# Topological sort
# ============================================================

def topological_sort(
    gates,
    available
):

    available = set(
        available
    )

    remaining = list(
        gates
    )

    ordered = []

    while remaining:

        progress = False

        for gate in remaining[:]:

            ready = all(
                signal in available
                for signal in gate["in"]
            )

            if not ready:
                continue

            ordered.append(
                gate
            )

            available.add(
                gate["out"]
            )

            remaining.remove(
                gate
            )

            progress = True

        if not progress:

            details = []

            for gate in remaining[:30]:

                details.append(
                    "    "
                    + gate["out"]
                    + " <- "
                    + ", ".join(
                        gate["in"]
                    )
                )

            raise RuntimeError(
                "\nCannot topologically sort "
                "the combinational network.\n\n"
                "The following gates have unresolved "
                "inputs:\n\n"
                +
                "\n".join(details)
            )

    return ordered


# ============================================================
# C expression
# ============================================================

def gate_expression(gate):

    typ = gate["type"]

    inputs = gate["in"]

    if typ == "and":

        return " & ".join(
            f"({x})"
            for x in inputs
        )

    if typ == "or":

        return " | ".join(
            f"({x})"
            for x in inputs
        )

    if typ == "nand":

        return (
            "!("
            + " & ".join(
                f"({x})"
                for x in inputs
            )
            + ")"
        )

    if typ == "nor":

        return (
            "!("
            + " | ".join(
                f"({x})"
                for x in inputs
            )
            + ")"
        )

    if typ == "xor":

        return " ^ ".join(
            f"({x})"
            for x in inputs
        )

    if typ == "xnor":

        return (
            "!("
            + " ^ ".join(
                f"({x})"
                for x in inputs
            )
            + ")"
        )

    if typ == "not":

        if len(inputs) != 1:

            raise RuntimeError(
                "NOT gate must have exactly "
                "one input."
            )

        return f"!({inputs[0]})"

    if typ == "buf":

        if len(inputs) != 1:

            raise RuntimeError(
                "BUF gate must have exactly "
                "one input."
            )

        return f"({inputs[0]})"

    raise RuntimeError(
        f"Unsupported gate type: {typ}"
    )


# ============================================================
# Emit gates
# ============================================================

def emit_gates(
    code,
    gates,
    title
):

    code.append(
        f"    /* {title} */\n"
    )

    for gate in gates:

        expr = gate_expression(
            gate
        )

        code.append(
            f"    {gate['out']} = {expr};\n"
        )

    code.append("\n")


# ============================================================
# Generate evaluator
# ============================================================

def generate_eval(data):

    module = data["module"]

    input_order = data["input_order"]

    inputs = data["inputs"]

    clocks = data["clocks"]

    outputs = data["outputs"]

    wires = data["wires"]

    dffs = data["dffs"]

    gates = data["gates"]

    # --------------------------------------------------------
    # DFF Q signals are persistent state.
    # --------------------------------------------------------

    state_q = {
        dff["q"]
        for dff in dffs
    }

    # --------------------------------------------------------
    # These signals already exist before combinational
    # evaluation.
    # --------------------------------------------------------

    available = set(
        input_order
        + list(state_q)
    )

    # --------------------------------------------------------
    # Sort combinational gates.
    # --------------------------------------------------------

    sorted_gates = topological_sort(
        gates,
        available
    )

    code = []

    # ========================================================
    # Includes
    # ========================================================

    code.append(
        '#include "hal.h"\n'
    )

    code.append(
        '#include "simpleserial.h"\n'
    )

    code.append(
        "#include <stdint.h>\n\n"
    )

    # ========================================================
    # Persistent DFF state
    # ========================================================

    if dffs:

        code.append(
            "/* =====================================================\n"
        )

        code.append(
            " * Persistent DFF state\n"
        )

        code.append(
            " * ===================================================== */\n"
        )

        for dff in dffs:

            code.append(
                f"static uint8_t "
                f"{dff['q']} = 0;\n"
            )

        code.append("\n")

    # ========================================================
    # Previous clock state
    # ========================================================

    for clock in clocks:

        code.append(
            f"static uint8_t "
            f"prev_{clock} = 0;\n"
        )

    if clocks:

        code.append("\n")

    # ========================================================
    # Evaluator function
    # ========================================================

    code.append(
        f"uint64_t {module}_eval("
        f"const uint8_t *buf)\n"
    )

    code.append(
        "{\n\n"
    )

    # ========================================================
    # Declare original inputs
    # ========================================================

    for signal in input_order:

        code.append(
            f"    uint8_t {signal};\n"
        )

    code.append("\n")

    # ========================================================
    # Declare local wires
    # ========================================================

    local_wires = [

        x
        for x in wires

        if x not in state_q
        and x not in input_order
        and x not in outputs
    ]

    for signal in local_wires:

        code.append(
            f"    uint8_t {signal};\n"
        )

    # ========================================================
    # Declare outputs
    # ========================================================

    for signal in outputs:

        if signal in input_order:
            continue

        if signal in local_wires:
            continue

        code.append(
            f"    uint8_t {signal};\n"
        )

    # ========================================================
    # Declare next-state variables
    # ========================================================

    for dff in dffs:

        code.append(
            f"    uint8_t next_{dff['q']};\n"
        )

    code.append("\n")

    # ========================================================
    # Input unpacking
    #
    # IMPORTANT:
    #
    # Use input_order, NOT clocks + inputs.
    #
    # This preserves the exact Verilog declaration order.
    #
    # Example:
    #
    #   input CK,G0,G1,G2,G3;
    #
    # produces:
    #
    #   CK = bit 4
    #   G0 = bit 3
    #   G1 = bit 2
    #   G2 = bit 1
    #   G3 = bit 0
    #
    # ========================================================

    total_bits = len(
        input_order
    )

    for index, signal in enumerate(
        input_order
    ):

        bit_position = (
            total_bits
            - 1
            - index
        )

        byte_index = (
            bit_position // 8
        )

        bit_index = (
            bit_position % 8
        )

        code.append(
            f"    {signal} = "
            f"(buf[{byte_index}] >> "
            f"{bit_index}) & 1;\n"
        )

    code.append("\n")

    # ========================================================
    # First combinational evaluation
    #
    # This calculates D inputs using the OLD DFF state.
    # ========================================================

    emit_gates(
        code,
        sorted_gates,
        "Combinational logic"
    )

    # ========================================================
    # Calculate DFF next state
    # ========================================================

    if dffs:

        code.append(
            "    /* DFF next-state calculation */\n"
        )

        for dff in dffs:

            code.append(
                f"    next_{dff['q']} = "
                f"{dff['d']};\n"
            )

        code.append("\n")

    # ========================================================
    # Rising-edge detection
    # ========================================================

    if dffs:

        code.append(
            "    /* Rising-edge DFF update */\n"
        )

        for clock in clocks:

            code.append(
                f"    if ({clock} && "
                f"!prev_{clock})\n"
            )

            code.append(
                "    {\n"
            )

            for dff in dffs:

                if dff["clock"] == clock:

                    code.append(
                        f"        {dff['q']} = "
                        f"next_{dff['q']};\n"
                    )

            code.append(
                "    }\n\n"
            )

        # ----------------------------------------------------
        # Save current clock state.
        # ----------------------------------------------------

        for clock in clocks:

            code.append(
                f"    prev_{clock} = "
                f"{clock};\n"
            )

        code.append("\n")

        # ----------------------------------------------------
        # Recalculate combinational logic after the DFF
        # state changes.
        # ----------------------------------------------------

        emit_gates(
            code,
            sorted_gates,
            "Combinational logic after clock edge"
        )

    # ========================================================
    # Pack primary outputs
    # ========================================================

    code.append(
        "    /* Pack primary outputs */\n"
    )

    if not outputs:

        code.append(
            "    return 0;\n"
        )

    else:

        code.append(
            "    return "
        )

        for index, output in enumerate(
            outputs
        ):

            shift = (
                len(outputs)
                - 1
                - index
            )

            if index != len(outputs) - 1:

                code.append(
                    f"((uint64_t){output} << "
                    f"{shift}) | "
                )

            else:

                code.append(
                    f"((uint64_t){output} << "
                    f"{shift});\n"
                )

    code.append(
        "}\n\n"
    )

    return code


# ============================================================
# Emit SimpleSerial command
# ============================================================

def emit_simpleserial(
    code,
    module,
    input_bits,
    output_bits
):

    input_bytes = max(
        1,
        (input_bits + 7) // 8
    )

    output_bytes = max(
        1,
        (output_bits + 7) // 8
    )

    code.append(
        "#if SS_VER == SS_VER_2_1\n\n"
    )

    code.append(
        f"uint8_t {module}_cmd(\n"
    )

    code.append(
        "    uint8_t cmd,\n"
    )

    code.append(
        "    uint8_t scmd,\n"
    )

    code.append(
        "    uint8_t len,\n"
    )

    code.append(
        "    uint8_t *buf)\n"
    )

    code.append(
        "{\n"
    )

    code.append(
        f"    if (len != {input_bytes})\n"
    )

    code.append(
        "        return SS_ERR_LEN;\n\n"
    )

    code.append(
        "    uint64_t result;\n\n"
    )

    code.append(
        "    trigger_high();\n\n"
    )

    code.append(
        f"    result = {module}_eval(buf);\n\n"
    )

    code.append(
        "    for(volatile uint16_t i = 0; "
        "i < 1000; i++);\n\n"
    )

    code.append(
        "    trigger_low();\n\n"
    )

    # ========================================================
    # Output buffer
    # ========================================================

    code.append(
        f"    uint8_t out[{output_bytes}];\n\n"
    )

    for i in range(output_bytes):

        shift = (
            output_bytes
            - 1
            - i
        ) * 8

        code.append(
            f"    out[{i}] = "
            f"(uint8_t)(result >> {shift});\n"
        )

    code.append("\n")

    code.append(
        f"    simpleserial_put("
        f"'r', {output_bytes}, out);\n\n"
    )

    code.append(
        "    return 0x00;\n"
    )

    code.append(
        "}\n\n"
    )

    code.append(
        "#endif\n\n"
    )


# ============================================================
# Emit main
# ============================================================

def emit_main(
    code,
    module,
    input_bits
):

    input_bytes = max(
        1,
        (input_bits + 7) // 8
    )

    code.append(
        "int main(void)\n"
    )

    code.append(
        "{\n"
    )

    code.append(
        "    platform_init();\n"
    )

    code.append(
        "    init_uart();\n"
    )

    code.append(
        "    trigger_setup();\n\n"
    )

    code.append(
        "    simpleserial_init();\n\n"
    )

    code.append(
        "#if SS_VER == SS_VER_2_1\n"
    )

    code.append(
        f"    simpleserial_addcmd("
        f"0x01, "
        f"{input_bytes}, "
        f"{module}_cmd);\n"
    )

    code.append(
        "#endif\n\n"
    )

    code.append(
        "    while(1)\n"
    )

    code.append(
        "        simpleserial_get();\n"
    )

    code.append(
        "}\n"
    )


# ============================================================
# Generate complete C file
# ============================================================

def generate_c(data):

    module = data["module"]

    input_order = data["input_order"]

    outputs = data["outputs"]

    code = generate_eval(
        data
    )

    input_bits = len(
        input_order
    )

    output_bits = len(
        outputs
    )

    emit_simpleserial(
        code,
        module,
        input_bits,
        output_bits
    )

    emit_main(
        code,
        module,
        input_bits
    )

    return "".join(code)


# ============================================================
# Print circuit information
# ============================================================

def print_info(data):

    counts = gate_statistics(
        data["gates"]
    )

    inverter_count = counts["not"]

    logic_count = (
        counts["and"]
        + counts["nand"]
        + counts["or"]
        + counts["nor"]
        + counts["xor"]
        + counts["xnor"]
        + counts["buf"]
    )

    total_gate_count = (
        inverter_count
        + logic_count
    )

    print(
        f"  Module       : {data['module']}"
    )

    print(
        f"  Data inputs  : {len(data['inputs'])}"
    )

    print(
        f"  Clock inputs : {len(data['clocks'])}"
    )

    print(
        f"  Outputs      : {len(data['outputs'])}"
    )

    print(
        f"  Wires        : {len(data['wires'])}"
    )

    print(
        f"  Inverters    : {inverter_count}"
    )

    print(
        f"  AND gates    : {counts['and']}"
    )

    print(
        f"  NAND gates   : {counts['nand']}"
    )

    print(
        f"  OR gates     : {counts['or']}"
    )

    print(
        f"  NOR gates    : {counts['nor']}"
    )

    if counts["xor"]:

        print(
            f"  XOR gates    : {counts['xor']}"
        )

    if counts["xnor"]:

        print(
            f"  XNOR gates   : {counts['xnor']}"
        )

    if counts["buf"]:

        print(
            f"  BUF gates    : {counts['buf']}"
        )

    print(
        f"  Logic gates  : {logic_count}"
    )

    print(
        f"  Total gates  : {total_gate_count}"
    )

    print(
        f"  DFFs         : {len(data['dffs'])}"
    )

    print(
        f"  Input order  : "
        f"{', '.join(data['input_order'])}"
    )

    print(
        f"  Clock signal : "
        f"{', '.join(data['clocks'])}"
    )


# ============================================================
# Convert one file
# ============================================================

def convert_file(
    filename,
    output_dir="eval_c"
):

    print()

    print(
        "=============================================="
    )

    print(
        f"Converting: {filename}"
    )

    print(
        "=============================================="
    )

    data = parse_verilog(
        filename
    )

    print_info(
        data
    )

    code = generate_c(
        data
    )

    os.makedirs(
        output_dir,
        exist_ok=True
    )

    outfile = os.path.join(
        output_dir,
        data["module"] + "_eval.c"
    )

    with open(
        outfile,
        "w",
        encoding="utf-8"
    ) as f:

        f.write(code)

    print()

    print(
        f"Generated: {outfile}"
    )

    return outfile


# ============================================================
# Convert directory
# ============================================================

def convert_directory(
    directory,
    output_dir="eval_c"
):

    files = []

    for name in os.listdir(
        directory
    ):

        if name.lower().endswith(
            ".v"
        ):

            files.append(
                os.path.join(
                    directory,
                    name
                )
            )

    files.sort()

    if not files:

        raise RuntimeError(
            f"No .v files found in {directory}"
        )

    print()

    print(
        f"Found {len(files)} Verilog files."
    )

    print()

    successful = 0

    failed = 0

    for filename in files:

        try:

            convert_file(
                filename,
                output_dir
            )

            successful += 1

        except Exception as e:

            failed += 1

            print()

            print(
                "ERROR converting:",
                filename
            )

            print(
                "       ",
                e
            )

    print()

    print(
        "=============================================="
    )

    print(
        "Conversion complete"
    )

    print(
        "=============================================="
    )

    print(
        f"Successful: {successful}"
    )

    print(
        f"Failed    : {failed}"
    )

    print(
        f"Output    : {output_dir}"
    )


# ============================================================
# Main
# ============================================================

def main():

    if len(sys.argv) < 2:

        print()

        print(
            "ISCAS89 Sequential Verilog -> C converter"
        )

        print()

        print(
            "Single file:"
        )

        print(
            "  python verilog_to_eval_seq.py "
            "benchmarks/s27.v"
        )

        print()

        print(
            "Another circuit:"
        )

        print(
            "  python verilog_to_eval_seq.py "
            "benchmarks/s298.v"
        )

        print()

        print(
            "Whole directory:"
        )

        print(
            "  python verilog_to_eval_seq.py "
            "benchmarks/"
        )

        print()

        print(
            "Custom output directory:"
        )

        print(
            "  python verilog_to_eval_seq.py "
            "benchmarks/ eval_c"
        )

        print()

        sys.exit(1)

    input_path = sys.argv[1]

    # --------------------------------------------------------
    # Optional output directory
    # --------------------------------------------------------

    if len(sys.argv) >= 3:

        output_dir = sys.argv[2]

    else:

        output_dir = "eval_c"

    # --------------------------------------------------------
    # Single file
    # --------------------------------------------------------

    if os.path.isfile(
        input_path
    ):

        try:

            convert_file(
                input_path,
                output_dir
            )

        except Exception as e:

            print()

            print(
                "ERROR:",
                e
            )

            sys.exit(1)

    # --------------------------------------------------------
    # Directory
    # --------------------------------------------------------

    elif os.path.isdir(
        input_path
    ):

        try:

            convert_directory(
                input_path,
                output_dir
            )

        except Exception as e:

            print()

            print(
                "ERROR:",
                e
            )

            sys.exit(1)

    # --------------------------------------------------------
    # Invalid path
    # --------------------------------------------------------

    else:

        print(
            "ERROR: input does not exist:",
            input_path
        )

        sys.exit(1)


# ============================================================
# Entry point
# ============================================================

if __name__ == "__main__":

    main()