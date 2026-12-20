"""Shared helpers for the IBM Quantum hardware experiments.

BB84 on one physical qubit. Only rounds where Alice and Bob used the same basis
are kept after sifting, so those are the only ones we need to run. That leaves
12 circuit types:

    Alice's bit (0/1) x basis (Z/X) x Eve (none / measures in Z / measures in X)

Each type is run many times (shots), and every shot's result is saved. The
analysis then builds BB84 rounds by drawing real hardware shots, choosing for
each qubit at random whether Eve attacks it (probability f), exactly as in the
protocol.
"""
import itertools
import json
import os
import datetime as dt

from qiskit import QuantumCircuit, ClassicalRegister, QuantumRegister

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
RESULTS = os.path.join(ROOT, "results", "hardware")
FIGURES = os.path.join(ROOT, "figures")

BASES = ("Z", "X")
EVE = ("none", "Z", "X")


def circuit_types(include_eve=True):
    eves = EVE if include_eve else ("none",)
    return [dict(bit=b, basis=B, eve=e)
            for b, B, e in itertools.product((0, 1), BASES, eves)]


def key(t):
    return f"bit{t['bit']}_{t['basis']}_eve{t['eve']}"


def bb84_circuit(bit, basis, eve):
    """Alice prepares, Eve (optionally) measures mid-circuit, Bob measures in Alice's basis.

    Classical bit 'bob' holds Bob's result. When Eve attacks, her result goes to
    a separate classical bit and the qubit is left in the state she measured,
    which is the same as Eve resending her result.
    """
    q = QuantumRegister(1, "q")
    bob = ClassicalRegister(1, "bob")
    regs = [q, bob]
    if eve != "none":
        evec = ClassicalRegister(1, "eve")
        regs.append(evec)
    qc = QuantumCircuit(*regs, name=key(dict(bit=bit, basis=basis, eve=eve)))
    if bit:
        qc.x(0)
    if basis == "X":
        qc.h(0)
    if eve != "none":
        if eve == "X":
            qc.h(0)
        qc.measure(0, evec[0])
        if eve == "X":
            qc.h(0)
    if basis == "X":
        qc.h(0)
    qc.measure(0, bob[0])
    return qc


def get_backend(name=None, fake=None):
    """Real IBM backend (needs a saved IBM Quantum account) or a local fake one for testing."""
    if fake:
        from qiskit_ibm_runtime import fake_provider
        cls = getattr(fake_provider, fake)
        return cls()
    from qiskit_ibm_runtime import QiskitRuntimeService
    service = QiskitRuntimeService()
    if name:
        return service.backend(name)
    return service.least_busy(operational=True, simulator=False)


def run_circuits(backend, circuits, shots, physical_qubit=None):
    """Transpile and run with SamplerV2. Returns {circuit name: list of Bob bits (0/1)} and the job id."""
    from qiskit.transpiler import generate_preset_pass_manager
    from qiskit_ibm_runtime import SamplerV2

    layout = [physical_qubit] if physical_qubit is not None else None
    pm = generate_preset_pass_manager(backend=backend, optimization_level=1,
                                      initial_layout=layout)
    isa = [pm.run(c) for c in circuits]
    sampler = SamplerV2(mode=backend)
    job = sampler.run(isa, shots=shots)
    res = job.result()
    out = {}
    for c, r in zip(circuits, res):
        out[c.name] = [int(s) for s in r.data.bob.get_bitstrings()]
    used_qubit = isa[0].layout.final_index_layout()[0] if isa[0].layout else physical_qubit
    return out, job.job_id(), used_qubit


def save_json(obj, name):
    os.makedirs(RESULTS, exist_ok=True)
    path = os.path.join(RESULTS, name)
    with open(path, "w") as fh:
        json.dump(obj, fh)
    return path


def now_utc():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
