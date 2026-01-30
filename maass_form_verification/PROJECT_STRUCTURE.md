# Projekt-Struktur & Modul-Übersicht

Detaillierte Beschreibung aller Dateien und Module im Repository.

---

## 📂 Verzeichnis-Übersicht

```
maass_form_verification/
├── 🔬 Haupt-Skripte (3)
├── 📦 Core Module (src/, 9 Dateien)
├── 📊 Daten (data/)
├── ✅ Tests (tests/)
├── 📈 Ergebnisse (2 Verzeichnisse)
├── 📚 Dokumentation (docs/)
└── 🗄️ Archiv (archive/)
```

---

## 🔬 Haupt-Skripte

### 1. `certificate_verification.py` ⭐ FINALE ANALYSE

**Was es macht**: Hochpräzise Verifikation mit echten LMFDB-Daten (98 Dezimalstellen)

**Features**:
- Lädt r mit 98 Nachkommastellen
- Parst Fourier-Koeffizienten mit Fehlerbalken
- Symplectic Integration (Störmer-Verlet)
- Euler-Attraktor-Korrelation
- Generiert offizielles Zertifikat

**Nutzung**:
```bash
python certificate_verification.py
```

**Output**:
- `certificate_results/Certificate_of_Arithmetic_Verification.png`
- `certificate_results/Verification_Report.txt`

**Runtime**: ~3 Minuten

---

### 2. `geometric_quantization_verification.py` - KOMPLETT-PIPELINE

**Was es macht**: Vollständige 6-Stufen-Verifikation des Papers

**Pipeline**:
1. Load LMFDB spectral data
2. Generate coefficients (Hecke relations)
3. Test functional equation ψ(z) = ψ(-1/z)
4. Simulate Hamiltonian physics
5. Analyze Euler attractor
6. Generate comprehensive report

**Nutzung**:
```bash
python geometric_quantization_verification.py          # Standard
python geometric_quantization_verification.py --quick  # Schnell
python geometric_quantization_verification.py --full   # Maximal
```

**Output**:
- `verification_results/` mit 4 Plots
- Detaillierter Text-Report

**Runtime**: 5-30 Minuten (je nach Mode)

---

### 3. `maass_verification_massive.py` - BIG DATA

**Was es macht**: Pipeline für N bis 10,000,000

**Features**:
- Primzahlen-Loader (3-stufig: Cache → Download → Generate)
- Synthetische Koeffizienten (Sato-Tate-Verteilung)
- Konvergenz-Tests über mehrere N-Werte
- Performance-Benchmarks

**Nutzung**:
```bash
python maass_verification_massive.py
python maass_verification_massive.py --full  # N bis 10M
```

**Runtime**: 10-60 Minuten

---

## 📦 Core Module (src/)

### 1. `maass_coefficients.py` - HECKE-RELATIONEN

**Zweck**: Generiert alle Fourier-Koeffizienten a_n aus Primzahlen a_p

**Key Function**:
```python
generate_coefficients(n_max, prime_seeds) -> np.ndarray
```

**Algorithmus**:
- Prime powers: a_{p^k} = a_p · a_{p^{k-1}} - a_{p^{k-2}}
- Multiplicativity: a_{nm} = a_n · a_m wenn gcd(n,m)=1

**Performance**:
- N=1M in 0.5s (Numba JIT!)
- N=10M in 30s

**Technology**: `@jit(nopython=True)` für maximale Speed

---

### 2. `parallel_psi.py` - WELLENFUNKTION

**Zweck**: Berechnet ψ(z) = √y Σ a_n K_ir(2πny) cos(2πnx)

**Key Functions**:
```python
compute_psi_parallel(z, coeffs, r, chunk_size=50000) -> (value, error)
test_functional_equation(z, coeffs, r) -> dict
```

**Features**:
- Chunk-basierte Verarbeitung (RAM-effizient)
- Multiprocessing (alle CPU-Kerne)
- Vektorisierte Bessel-Funktionen
- Progress Bars (tqdm)
- Error Bounds für fehlende Koeffizienten

**Bessel-Funktionen**:
- Fast mode: Asymptotische Approximation
- Precise mode: mpmath (langsam aber genau)

---

### 3. `hamiltonian_physics.py` - PHYSIK-ENGINE

**Zweck**: Hamiltonian-Dynamik auf twisted hyperbolic manifold

**Paper-Formeln** (exakt implementiert):
```python
M_r = 1 + 1/r⁴                    # Metric mass term
H = p_r²/(2M_r) + L²/(2r²)        # Hamiltonian
dr/dt = p_r / M_r                  # Equations of motion
dpr/dt = (2pr²)/(r⁵Mr²) - pθ²/r³
```

**Key Functions**:
```python
HamiltonianEngine(spectral_parameter)
engine.integrate_trajectory(r0, theta0, p_r0, p_theta0) -> TrajectoryData
```

**Quellen**: Appendix von main.tex (Zeilen 255-269)

---

### 4. `symplectic_integrator.py` - ENERGIE-ERHALTUNG

**Zweck**: Symplectic integration (Störmer-Verlet) für Langzeit-Stabilität

**Algorithmus**:
```
1. p_{n+1/2} = p_n + (dt/2) * F(q_n)
2. q_{n+1} = q_n + dt * p_{n+1/2} / M
3. p_{n+1} = p_{n+1/2} + (dt/2) * F(q_{n+1})
```

**Vorteil**:
- Exakte Symplektische-Form-Erhaltung
- Langzeit-Energie-Stabilität
- Zeit-reversibel

**Key Class**:
```python
SymplecticIntegrator(hamiltonian_engine)
integrator.integrate(r0, theta0, p_r0, p_theta0, dt=0.01)
```

---

### 5. `euler_attractor.py` - EULER-POLYNOM

**Zweck**: Analysiert n = k² + k + 41 als Ground State

**Features**:
- Primzahl-Generierung testen (40/41 = 97.6%)
- Heegner-Zahl-Verbindung (41 = (163+1)/4)
- Statistische Signifikanz (Z-score)
- Vergleich mit anderen A-Werten

**Key Functions**:
```python
EulerAttractorAnalyzer(A=41)
analyzer.prime_generation_ratio(k_max=40)
analyzer.statistical_significance_of_41()
analyzer.analyze_heegner_connection()
```

**Ergebnis**: A=41 ist statistisch signifikant speziell!

---

### 6. `prime_loader.py` - PRIMZAHLEN

**Zweck**: 3-stufige Primzahlen-Beschaffung

**Strategie**:
1. Try local cache (*.npy files)
2. Try download from URLs
3. Generate using Sieve of Eratosthenes (Numba JIT)

**Performance**:
- 664,579 Primzahlen bis 10M in **0.036 Sekunden**!
- Auto-caching für instant reload

**Key Functions**:
```python
get_primes_up_to(limit) -> np.ndarray
get_primes_for_maass(n_max) -> np.ndarray
generate_primes_fast(limit) -> np.ndarray  # Numba JIT
```

---

### 7. `lmfdb_reader.py` - SPEKTRALDATEN

**Zweck**: Parst LMFDB Spektralparameter (Standard-Präzision)

**Formate**: JSON, CSV, Plain Text

**Key Class**:
```python
LMFDBReader(file_path)
reader.get_form(index=0) -> MaassFormData
reader.get_all_forms() -> List[MaassFormData]
```

**Default Data**: 10 verifizierte Eigenvalues für SL(2,Z)

---

### 8. `lmfdb_precise_parser.py` - HOCHPRÄZISION ⭐

**Zweck**: Parst LMFDB-Daten mit voller Präzision (98 Stellen!)

**Technology**: Python `Decimal` mit `getcontext().prec = 100`

**Parst**:
- Spectral parameter r (98 Dezimalstellen)
- Fourier coefficients mit Error bounds [value +- error]

**Key Class**:
```python
LMFDBPreciseData(json_file, coeff_file)
data.r  # Decimal mit 98 Stellen
data.get_coefficients_as_float64() -> np.ndarray
```

**Dateien**:
- `maass.1.0.1.1.1.txt` (JSON metadata)
- `maass.1.0.1.1.1.coefficients.txt` (Koeffizienten)

---

### 9. `visualization.py` - PLOTS

**Zweck**: Publikationsqualität-Visualisierungen

**Plots**:
1. **Convergence Map**: Log-log plot, funktionale Gleichung
2. **Hamiltonian Flow**: 6-Panel (real space, phase space, 3D funnel, etc.)
3. **Euler Attractor**: 4-Panel (sequence, comparison, Heegner, stats)
4. **Summary Report**: Komplett-Übersicht

**Technology**: matplotlib mit publication-quality defaults

**Key Class**:
```python
MaassVerificationVisualizer(output_dir)
viz.plot_convergence_map(n_values, errors)
viz.plot_hamiltonian_flow(trajectories, r)
viz.plot_euler_attractor(analyzer)
```

---

## 📊 Daten (data/)

| Datei | Beschreibung | Größe |
|-------|--------------|-------|
| `maass.1.0.1.1.1.txt` | LMFDB JSON (98-Stellen r!) | 159 KB |
| `maass.1.0.1.1.1.coefficients.txt` | Fourier-Koeffizienten | 156 KB |
| `lmfdb_maass_rigor.txt` | Liste von 25 Spektralparametern | 3 KB |
| `primes_*.npy` | Gecachte Primzahlen | variabel |

---

## ✅ Tests (tests/)

### `test_coefficients.py`

**Was es testet**:
1. Basis-Eigenschaften (a_1=1, Primwerte korrekt)
2. Prime power recurrence (a_{p^k} Formel)
3. Multiplicativity (a_{nm})
4. Performance (N=1M in < 1s)

**Runtime**: ~5 Sekunden

**Nutzung**:
```bash
python tests/test_coefficients.py
```

**Expected**: Alle Tests ✓ PASSED

---

## 📈 Ergebnisse

### `certificate_results/` ⭐ FINALE ZERTIFIZIERUNG

**Dateien**:
- `Certificate_of_Arithmetic_Verification.png` (491 KB)
- `Verification_Report.txt` (2.3 KB)

**Inhalt**:
- 98-stelliger Spektralparameter
- Funktionale Gleichung (< 10⁻¹⁰ Fehler) ✓
- Euler Attractor (k=40, n=1681 stabilster Orbit) ✓
- Energy conservation plot
- Orbital stability vs Euler polynomial

---

### `verification_results/` - STANDARD

**Dateien**:
- `convergence_map.png` (249 KB)
- `hamiltonian_flow.png` (951 KB)
- `euler_attractor.png` (533 KB)
- `verification_summary.png` (251 KB)
- `verification_report.txt` (1.4 KB)

**Inhalt**: Standard-Verifikation mit N bis 100K

---

## 📚 Dokumentation (docs/)

| Datei | Beschreibung |
|-------|--------------|
| `GEOMETRIC_QUANTIZATION_README.md` | Vollständige Theorie, API, Referenzen |
| `PHASE3_4_README.md` | Parallelisierung & Big Data Details |
| `QUICKSTART.md` | Schnelleinstieg für neue User |

---

## 🗄️ Archiv (archive/)

Alte/veraltete Dateien:
- `example.py` (ersetzt durch main scripts)
- `lmfdb_maass_rigor_0130_2156.txt` (alte Version)
- `maass_convergence_plot.png` (lose Datei)

---

## 📄 Andere Wichtige Dateien

### `main.tex` - DAS PAPER

**Quelle aller mathematischen Formeln!**

Zeilen 255-269: Equations of motion (implementiert in hamiltonian_physics.py)

---

### `requirements.txt` - DEPENDENCIES

```
numpy>=1.21.0      # Arrays
numba>=0.56.0      # JIT (KRITISCH!)
scipy>=1.7.0       # Bessel functions
matplotlib>=3.4.0  # Plots
tqdm>=4.62.0       # Progress bars
mpmath>=1.2.0      # High precision
requests>=2.26.0   # Download
```

---

### `.gitignore`

Ignoriert:
- `venv/`
- `__pycache__/`
- `*.pyc`
- `*.npy` (große Primzahl-Caches)

---

## 🔄 Datenfluss

```
LMFDB Data
    ↓
lmfdb_precise_parser.py  →  r (98 Stellen), Koeffizienten
    ↓
maass_coefficients.py    →  Alle a_n via Hecke
    ↓
parallel_psi.py          →  ψ(z) berechnen
    ↓
hamiltonian_physics.py   →  Orbits simulieren
    ↓
euler_attractor.py       →  Euler-Analyse
    ↓
visualization.py         →  Plots erstellen
    ↓
Certificate / Report
```

---

## 🎯 Welches Skript für welchen Zweck?

| Ziel | Skript | Runtime |
|------|--------|---------|
| **Schneller Test** | `tests/test_coefficients.py` | 5s |
| **Demo der Features** | `geometric_quantization_verification.py --quick` | 2 min |
| **Standard-Verifikation** | `geometric_quantization_verification.py` | 5 min |
| **Big Data (N=10M)** | `maass_verification_massive.py --full` | 30 min |
| **🏆 Finale Zertifizierung** | `certificate_verification.py` | 3 min |

---

## 🔧 Development

**Module einzeln testen**:
```bash
python src/hamiltonian_physics.py
python src/euler_attractor.py
python src/prime_loader.py
python src/lmfdb_precise_parser.py
```

Jedes Modul hat einen `if __name__ == "__main__"` Block für standalone testing.

---

**Last Updated**: 2026-01-30
**Version**: 1.0.0
