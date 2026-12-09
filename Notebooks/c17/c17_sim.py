
# Auto generated simulator
# Source : c17.v


def c17_sim(in_val):

    # Inputs
    N1 = (in_val >> 4) & 1
    N2 = (in_val >> 3) & 1
    N3 = (in_val >> 2) & 1
    N6 = (in_val >> 1) & 1
    N7 = (in_val >> 0) & 1

    # Internal nodes
    N10 = int(not(N1 & N3))
    N11 = int(not(N3 & N6))
    N16 = int(not(N2 & N11))
    N19 = int(not(N11 & N7))
    N22 = int(not(N10 & N16))
    N23 = int(not(N16 & N19))

    # Outputs

    output = (
        (N22 << 1) |
        (N23 << 0) 

    )



    nodes = {

        "N10": N10,
        "N11": N11,
        "N16": N16,
        "N19": N19,
        "N22": N22,
        "N23": N23,

    }


    return output,nodes

