"""
A tiny quantum computer simulator built with NumPy.

Big idea:
  * A qubit state is a vector (a list of numbers called "amplitudes").
  * A quantum gate is a matrix. Applying a gate = matrix x vector.
  * Measuring picks one outcome at random, with probability |amplitude|^2.

Bit order: in |01>, the LEFT bit is qubit 0 and the RIGHT bit is qubit 1.
"""

import numpy as np

# ---------- 1. Basic states ----------
KET0 = np.array([1, 0], dtype=complex)   # |0>
KET1 = np.array([0, 1], dtype=complex)   # |1>

# ---------- 2. Gates ----------
I = np.array([[1, 0],                    # Identity: do nothing
              [0, 1]], dtype=complex)

X = np.array([[0, 1],                    # NOT: swaps |0> and |1>
              [1, 0]], dtype=complex)

H = np.array([[1, 1],                    # Hadamard: makes superposition
              [1, -1]], dtype=complex) / np.sqrt(2)

CNOT = np.array([[1, 0, 0, 0],           # |00> -> |00>
                 [0, 1, 0, 0],           # |01> -> |01>
                 [0, 0, 0, 1],           # |10> -> |11>
                 [0, 0, 1, 0]],          # |11> -> |10>
                dtype=complex)


# ---------- 3. Building and changing states ----------
def combine(*parts):
    """Join qubits (or gates) together using the Kronecker product."""
    result = parts[0]
    for part in parts[1:]:
        result = np.kron(result, part)
    return result


def apply_gate(state, gate):
    """Apply a gate to a state. This is just matrix multiplication."""
    if gate.shape[0] != state.size:
        raise ValueError("Gate size does not match state size.")
    return gate @ state


def is_unitary(gate):
    """A valid gate is unitary: (conjugate transpose) x gate = identity."""
    identity = np.eye(gate.shape[0])
    return np.allclose(gate.conj().T @ gate, identity)


# ---------- 4. Measurement ----------
def labels(state):
    """Names of all outcomes, such as ['00', '01', '10', '11']."""
    n_qubits = int(np.log2(state.size))
    return [format(i, f"0{n_qubits}b") for i in range(state.size)]


def probabilities(state):
    """Born rule: probability = |amplitude| squared."""
    probs = np.abs(state) ** 2
    return probs / probs.sum()           # remove tiny rounding errors


def measure_once(state, rng):
    """
    Measure every qubit one time.
    Returns the result AND the new (collapsed) state.
    """
    index = rng.choice(state.size, p=probabilities(state))
    collapsed = np.zeros_like(state)
    collapsed[index] = 1
    return labels(state)[index], collapsed


def run_shots(state, shots, rng):
    """
    Repeat "prepare the state, then measure it" many times.
    Returns how often each outcome appeared.
    """
    results = rng.choice(state.size, size=shots, p=probabilities(state))
    counts = np.bincount(results, minlength=state.size)
    return dict(zip(labels(state), counts.tolist()))


# ---------- 5. Printing ----------
def show(title, state, rng, shots=1000):
    """Print the amplitudes, probabilities, and simulated measurements."""
    print(f"\n=== {title} ===")
    for name, amp, prob in zip(labels(state), state, probabilities(state)):
        print(f"  |{name}>  amplitude = {amp.real:+.3f}   probability = {prob:.3f}")
    print(f"  Counts from {shots} shots: {run_shots(state, shots, rng)}")


# ---------- 6. Demos ----------
def main():
    rng = np.random.default_rng()        # random number generator

    # Check that every gate is legal
    for name, gate in [("I", I), ("X", X), ("H", H), ("CNOT", CNOT)]:
        assert is_unitary(gate), f"{name} is not unitary"

    # Demo 1: X flips 0 into 1
    show("X on |0>", apply_gate(KET0, X), rng)

    # Demo 2: H creates a 50/50 superposition
    plus = apply_gate(KET0, H)
    show("H on |0> (superposition)", plus, rng)

    # Demo 3: a second H undoes the first one
    show("H twice on |0>", apply_gate(plus, H), rng)

    # Demo 4: CNOT flips qubit 1 only when qubit 0 is 1
    state = combine(KET1, KET0)          # |10>
    show("CNOT on |10>", apply_gate(state, CNOT), rng)

    # Demo 5: Bell state (entanglement) = H on qubit 0, then CNOT
    state = combine(KET0, KET0)          # start at |00>
    state = apply_gate(state, combine(H, I))
    bell = apply_gate(state, CNOT)
    show("Bell state", bell, rng)

    # Demo 6: measuring collapses the state
    print("\n=== Collapse ===")
    first, after = measure_once(bell, rng)
    second, _ = measure_once(after, rng)
    print(f"  First measurement:  {first}")
    print(f"  Second measurement: {second}  (always matches the first)")


if __name__ == "__main__":
    main()