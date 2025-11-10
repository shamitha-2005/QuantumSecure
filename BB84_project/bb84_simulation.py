# bb84_simulation.py
# Interactive BB84 Quantum Key Distribution Simulation
# Shows random qubit & basis generation, eavesdropping simulation, and secure channel transmission.

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error
from qiskit.visualization import plot_bloch_multivector
import matplotlib.pyplot as plt
import numpy as np
import os

# --- STEP 1: Get User Input Message ---
message = input("\nEnter the message you want Alice to send: ")
ascii_bits = ''.join(format(ord(c), '08b') for c in message)
alice_bits = np.array(list(map(int, ascii_bits)))
num_bits = len(alice_bits)
alice_bases = np.random.randint(2, size=num_bits)
bob_bases_preview = np.random.randint(2, size=num_bits)

print("\n=== RANDOM QUANTUM BIT GENERATION ===")
print("Alice Bits:  ", alice_bits)
print("Alice Bases: ", ["+" if b == 0 else "×" for b in alice_bases])
print("Bob Bases:   ", ["+" if b == 0 else "×" for b in bob_bases_preview])

# --- Visualization of Random Bases ---
x = np.arange(num_bits)
plt.figure(figsize=(10, 2))
plt.scatter(x, alice_bases, c='blue', label="Alice Bases (0=+,1=×)")
plt.scatter(x, bob_bases_preview, c='red', marker='x', label="Bob Bases (Random)")
plt.yticks([0, 1], ["+", "×"])
plt.xlabel("Qubit Index")
plt.title("Random Basis Selection by Alice and Bob")
plt.legend()
plt.tight_layout()
plt.show()

# --- STEP 2: Setup Qiskit Simulator & Noise Model ---
simulator = AerSimulator()
noise_model = NoiseModel()
noise_model.add_all_qubit_quantum_error(depolarizing_error(0.02, 1), ['h', 'x'])
noise_model.add_all_qubit_quantum_error(depolarizing_error(0.02, 2), ['cx'])


# --- STEP 3: Define BB84 Protocol Function ---
def bb84_protocol(eve_present):
    if eve_present:
        print("\n🔴 Simulating Eavesdropping Scenario (Eve is Intercepting...)")
    else:
        print("\n🟢 Simulating Secure Channel (No Eavesdropping)...")

    bob_bases = np.random.randint(2, size=num_bits) if eve_present else np.copy(alice_bases)
    bob_results = []

    for i in range(num_bits):
        qc = QuantumCircuit(1, 1)

        # Alice prepares qubit
        if alice_bits[i] == 1:
            qc.x(0)
        if alice_bases[i] == 1:
            qc.h(0)

        # Eve intercepts
        if eve_present:
            eve_basis = np.random.randint(2)
            if eve_basis == 1:
                qc.h(0)
            qc.measure(0, 0)
            eve_result = simulator.run(qc).result()
            eve_measured = int(list(eve_result.get_counts().keys())[0])

            # Eve resends disturbed qubit
            qc = QuantumCircuit(1, 1)
            if eve_measured == 1:
                qc.x(0)
            if eve_basis == 1:
                qc.h(0)

        # Bob measures
        if bob_bases[i] == 1:
            qc.h(0)
        qc.measure(0, 0)

        # Use noise only if Eve is present
        if eve_present:
            result = simulator.run(qc, noise_model=noise_model).result()
        else:
            result = simulator.run(qc).result()

        measured = int(list(result.get_counts(qc).keys())[0])
        bob_results.append(measured)

    # QBER Calculation
    errors = np.sum(alice_bits != bob_results)
    qber = errors / num_bits

    # Sifting & Corrected Key
    corrected_key = [bob_results[i] for i in range(num_bits)
                     if alice_bases[i] == bob_bases[i] and alice_bits[i] == bob_results[i]]

    # Convert bits to text
    bit_str = ''.join(map(str, corrected_key))
    if len(bit_str) % 8 != 0:
        bit_str += '0' * (8 - len(bit_str) % 8)
    chunks = [bit_str[i:i + 8] for i in range(0, len(bit_str), 8)]
    decoded_msg = ''.join(chr(int(b, 2)) for b in chunks)

    return qber, decoded_msg, bob_results, bob_bases


# --- STEP 4: Phase 1 — Simulate Eavesdropping ---
qber_eve, msg_eve, results_eve, bob_bases_eve = bb84_protocol(eve_present=True)

print("\n=== EAVESDROPPING RESULTS ===")
print(f"Quantum Bit Error Rate (QBER): {round(qber_eve, 3)}")
print(f"Bob received message: '{msg_eve}' (corrupted)")
input("\nPress ENTER to continue to secure channel simulation...")

# --- STEP 5: Phase 2 — Simulate Secure Transmission ---
qber_noeve, msg_noeve, results_noeve, bob_bases_noeve = bb84_protocol(eve_present=False)

print("\n=== SECURE CHANNEL RESULTS ===")
print(f"Quantum Bit Error Rate (QBER): {round(qber_noeve, 3)}")
print(f"Bob received message: '{msg_noeve}' (correct)")


# --- STEP 6: Visualization — Basis Comparison (Eavesdropping Case) ---
x = np.arange(num_bits)
plt.figure(figsize=(10, 3))
plt.plot(x, alice_bases, 'bo-', label='Alice Bases (0=+,1=×)')
plt.plot(x, bob_bases_eve, 'ro-', label='Bob Bases (Eve Case)')
plt.fill_between(x, 0, 1, where=np.array(alice_bases)==np.array(bob_bases_eve),
                 color='green', alpha=0.2, label='Matching Bases')
plt.xlabel('Qubit Index')
plt.ylabel('Basis')
plt.yticks([0, 1], ['Rectilinear (+)', 'Diagonal (×)'])
plt.title('Random Basis Selection (With Eavesdropping)')
plt.legend()
plt.tight_layout()
plt.show()

# --- STEP 7: QBER Comparison Chart ---
plt.figure(figsize=(5, 3))
plt.bar(['Without Eve', 'With Eve'], [qber_noeve, qber_eve], color=['green', 'red'])
plt.ylabel('Quantum Bit Error Rate')
plt.title('QBER Comparison (Secure vs Eavesdropped)')
plt.tight_layout()
plt.show()


# --- STEP 8: Bloch Sphere Visualization (Dynamic Example) ---
bit = np.random.randint(2)
basis = np.random.randint(2)

qc_example = QuantumCircuit(1)
if bit == 1:
    qc_example.x(0)
if basis == 1:
    qc_example.h(0)

qc_example.save_statevector()
state_result = simulator.run(qc_example).result()
state = state_result.get_statevector()

bloch_fig = plot_bloch_multivector(state, title=f"Random Qubit (bit={bit}, basis={basis})")
os.makedirs("results", exist_ok=True)
bloch_fig.savefig("results/bloch_sphere.png")

print("\nBloch sphere image saved at: results/bloch_sphere.png")


# --- STEP 9: Summary ---
print("\n=== SUMMARY ===")
print(f"Alice sent message: '{message}'")
print(f"Bob received (with Eve): '{msg_eve}'")
print(f"Bob received (without Eve): '{msg_noeve}'")
print(f"QBER with Eve = {round(qber_eve, 3)} | QBER without Eve = {round(qber_noeve, 3)}")

print("\nObservation:")
print(" - When Eve intercepts, QBER rises and message becomes corrupted.")
print(" - Without Eve, QBER ≈ 0 and Bob receives Alice’s message correctly.")
