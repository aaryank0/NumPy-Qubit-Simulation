# Qubit Simulator

## Description
This project simulates a small quantum computer using Python and NumPy.
It runs on an ordinary computer. No quantum hardware is used.

- A qubit state is stored as a vector (a list of numbers called amplitudes).
- A gate is stored as a matrix (a grid of numbers).
- Applying a gate means multiplying the matrix by the vector.
- Qubits are combined with the Kronecker product (np.kron).
- The chance of a result is the size of its amplitude, squared.
- Measuring is a weighted random pick.

In a label such as 10, the left bit is qubit 0 and the right bit is qubit 1.

## Gates
- I: does nothing
- X: swaps 0 and 1
- H: turns 0 or 1 into an equal mix of both (superposition)
- CNOT: flips qubit 1 only when qubit 0 is 1

## Installation
1. Install Python 3
2. Run `python3 -m pip install numpy`

## Usage
Run `python3 qubit_sim.py` in the project folder.

## Demos
1. X on 0: always 1
2. H on 0: about half 0 and half 1
3. H twice on 0: always 0
4. CNOT on 10: always 11
5. H then CNOT (Bell state): about half 00 and half 11
6. Measuring the Bell state twice: both results match

Measurement is random, so results can change from run to run.

## Limitations
- CNOT works on exactly two qubits, with qubit 0 as the control.
- Only the real part of each amplitude is printed.
- The simulated gates never make errors.
- Memory use doubles with each added qubit.

# Learning Guide

qubit -> vector -> probability -> gate -> superposition -> two qubits -> entanglement

## The Big Picture
The program does three things: prepare a state, apply gates, then measure.
It calculates the chance of each result, then pretends to measure many times.
Each repeat is called a shot. 1000 shots is like flipping a coin 1000 times.

## 1. Bit and Qubit
- A bit is the basic unit of a normal computer. It is 0 or 1.
- A qubit is the quantum version. Its state can be 0, 1, or a combination of both.
- When you measure (read) it, you still only get 0 or 1.
- |0> means a qubit that is 0. |10> means the first is 1 and the second is 0.

## 2. The State Is a List of Numbers
A vector is an ordered list of numbers. A qubit's vector is:
[number for 0, number for 1]

- [1, 0] means definitely 0.
- [0, 1] means definitely 1.

These numbers are called amplitudes. An amplitude is not a probability.

## 3. From Amplitude to Probability
Take the size of an amplitude and square it. This is the Born rule.
The chances must add to 1.

- [0.707, 0.707] gives 50/50.
- [0.707, -0.707] also gives 50/50, because a negative times a negative is positive.
- [0.6, 0.8] gives 36% for 0 and 64% for 1.

Amplitudes can also be complex numbers, but this project's gates don't need them.

In the code:

```python
def probabilities(state):
    probs = np.abs(state) ** 2
    return probs / probs.sum()
```

- np.abs takes the size of each number, ignoring any minus sign.
- ** 2 squares each one.
- Dividing by the total removes tiny rounding errors.

measure_once then makes a weighted random pick:

```python
index = rng.choice(state.size, p=probabilities(state))
```

The chain: vector -> square -> probability -> random pick.

## 4. Gates Change the State
A gate is stored as a matrix (a grid of numbers).
Each row of the grid multiplies the vector to make one new number.

X, the flip gate, applied to [0.6, 0.8]:

```
X = [0 1]
    [1 0]

top:    (0 x 0.6) + (1 x 0.8) = 0.8
bottom: (1 x 0.6) + (0 x 0.8) = 0.6
```

The result is [0.8, 0.6]. The two numbers swap, so the chances swap too:
before X it was 36% for 0 and 64% for 1, after X it is 64% and 36%.

In the code, @ means matrix multiplication:

```python
return gate @ state
```

## 5. Superposition and Interference
H mixes the two numbers. For a state [a, b]:

```
new top    = 0.707 x (a + b)
new bottom = 0.707 x (a - b)
```

H on [1, 0] gives [0.707, 0.707], a 50/50 superposition.
Superposition means both amplitudes are nonzero.

```python
plus = apply_gate(KET0, H)
```

A second H brings the state back to 0. The positive and negative parts
cancel for the result 1. This canceling is called interference.
Ordinary probabilities can't be negative, so they can't cancel like this.
Quantum algorithms use interference to cancel wrong answers.

## 6. Two Qubits
Two qubits have four results, so the vector is ordered [00, 01, 10, 11].
The Kronecker product (np.kron) builds it from two small vectors.
CNOT flips the second qubit only if the first qubit is 1.

## 7. Entanglement and Collapse
This creates the Bell state:

```
[1, 0, 0, 0]          start: 00
[0.707, 0, 0.707, 0]  after H on the first qubit: 00 or 10
[0.707, 0, 0, 0.707]  after CNOT: 00 or 11
```

- Each qubit alone looks random, but the two always match. This is entanglement.
- Measuring picks 00 or 11, and the state becomes that result. This is collapse.
- Measuring again right away gives the same answer.

## Practice
1. For [0.6, 0.8], what is the chance of measuring 1?
2. Apply X to [0.6, 0.8]. What is the new vector?
3. After that, what is the chance of measuring 1?
4. Apply H to [1, 0]. What is the new vector?
5. Apply H again to [0.707, 0.707]. What do you get?

## Answers
1. 0.8 squared = 0.64, or 64%
2. [0.8, 0.6]
3. 0.6 squared = 0.36, or 36%
4. [0.707, 0.707]
5. [1, 0] after rounding
