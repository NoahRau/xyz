# Quick Reference Guide

## 🚀 Häufigste Kommandos

### Setup (einmalig)
```bash
cd maass_form_verification
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Virtual Environment aktivieren
```bash
source venv/bin/activate  # Immer zuerst!
```

---

## 📊 Verifikations-Modi

### 1. Quick Test (30 Sekunden) ⚡
```bash
python tests/test_coefficients.py
```
**Was es macht**: Testet Hecke-Relationen, N=1M Performance
**Output**: Konsole only

### 2. Standard Verification (5 Minuten) 📈
```bash
python geometric_quantization_verification.py
```
**Was es macht**: Vollständige 6-Stufen-Pipeline
**Output**: `verification_results/` (5 PNG + Report)

### 3. Quick Mode (2 Minuten) ⚡📈
```bash
python geometric_quantization_verification.py --quick
```
**Was es macht**: Wie Standard, aber N=10K statt 100K
**Output**: `verification_results/` (5 PNG + Report)

### 4. Final Certificate (3 Minuten) 🏆
```bash
python certificate_verification.py
```
**Was es macht**: Hochpräzision (98 Stellen), Symplectic Integration
**Output**: `certificate_results/` (Certificate + Report)

### 5. Big Data (30-60 Minuten) 🐘
```bash
python maass_verification_massive.py
```
**Was es macht**: N bis 1M, Konvergenz-Analyse
**Output**: Plots + Performance-Metriken

### 6. Big Data FULL (Stunden) 🐘💪
```bash
python maass_verification_massive.py --full
```
**Was es macht**: N bis 10M
**Output**: Konvergenz-Plots, Benchmarks

---

## 🔧 Einzelne Module testen

### Hamiltonian Physics
```bash
python src/hamiltonian_physics.py
```

### Symplectic Integrator
```bash
python src/symplectic_integrator.py
```

### Euler Attractor
```bash
python src/euler_attractor.py
```

### Prime Loader
```bash
python src/prime_loader.py
```

### LMFDB Parser (Hochpräzision)
```bash
python src/lmfdb_precise_parser.py
```

---

## 📁 Output-Verzeichnisse

### verification_results/
```
convergence_map.png       # Funktionale Gleichung ψ(z) = ψ(-1/z)
hamiltonian_flow.png      # 6-Panel: Real/Phase/3D/Energy
euler_attractor.png       # 4-Panel: Primes/Comparison/Heegner/Stats
verification_summary.png  # Gesamt-Übersicht
verification_report.txt   # Text-Report
```

### certificate_results/
```
Certificate_of_Arithmetic_Verification.png  # Offizielles Zertifikat
Verification_Report.txt                      # Hochpräzisions-Bericht
```

---

## 🎯 Checkliste: Komplett-Verifikation

```bash
# 1. Environment aktivieren
source venv/bin/activate

# 2. Tests laufen lassen
python tests/test_coefficients.py

# 3. Standard-Verifikation
python geometric_quantization_verification.py

# 4. Final Certificate
python certificate_verification.py

# 5. Ergebnisse prüfen
ls -lh verification_results/
ls -lh certificate_results/

# 6. Reports lesen
cat verification_results/verification_report.txt
cat certificate_results/Verification_Report.txt
```

**Erwartete Gesamtzeit**: ~10 Minuten

---

## 📊 Welcher Modus wofür?

| Ziel | Kommando | Zeit | Output |
|------|----------|------|--------|
| **Schneller Test** | `test_coefficients.py` | 30s | Konsole |
| **Demo zeigen** | `geometric_quantization_verification.py --quick` | 2min | 5 Plots |
| **Standard-Analyse** | `geometric_quantization_verification.py` | 5min | 5 Plots |
| **Paper-Submission** | `certificate_verification.py` | 3min | Zertifikat |
| **Big Data Research** | `maass_verification_massive.py` | 30min | Konvergenz |
| **Maximale Präzision** | `maass_verification_massive.py --full` | Stunden | N=10M |

---

## 🔍 Ergebnisse interpretieren

### Test Suite (test_coefficients.py)
```
✓ a_1 = 1.0                    → Normierung korrekt
✓ Prime coefficients set       → Seeds geladen
✓ Prime power recurrence       → a_{p^k} Formel
✓ Multiplicativity            → a_{nm} = a_n · a_m
✓ Performance (< 1s)          → N=1M schnell genug
```

### Functional Equation
```
Relative error < 10^-10       → ✓ EXZELLENT (Ziel erreicht)
Relative error < 10^-5        → ✓ GUT
Relative error < 10^-2        → ⚠️ AKZEPTABEL (Mehr N nötig)
Relative error > 0.1          → ❌ PROBLEM (Koeffizienten falsch)
```

### Euler Attractor
```
Prime ratio = 97.6%           → ✓ HÖCHSTER WERT (A=41)
Z-score = 2.13                → ✓ Statistisch signifikant
Heegner matches = True        → ✓ Theorie bestätigt
```

### Hamiltonian Energy
```
Energy error < 1%             → ✓ EXZELLENT (Symplectic)
Energy error < 5%             → ✓ GUT
Energy error < 10%            → ⚠️ AKZEPTABEL
Energy error > 10%            → ❌ Kleinerer dt nötig
```

---

## 🐛 Troubleshooting

### "ModuleNotFoundError: No module named 'numba'"
```bash
# Lösung: Dependencies installieren
pip install -r requirements.txt
```

### "python: command not found"
```bash
# Lösung: python3 verwenden
python3 <skript>.py
```

### "Virtual environment not activated"
```bash
# Lösung: venv aktivieren
source venv/bin/activate
```

### Plots werden nicht angezeigt (Headless Server)
```bash
# Lösung: Backend auf Agg setzen
export MPLBACKEND=Agg
python <skript>.py
```

### "Memory Error" bei N=10M
```bash
# Lösung: Chunk size reduzieren oder weniger N
# In Code: chunk_size=50000 → chunk_size=10000
```

### Lange Laufzeit
```bash
# Lösung: Quick mode oder kleineres N
python geometric_quantization_verification.py --quick
```

---

## 📖 Dokumentation finden

| Frage | Datei |
|-------|-------|
| Was macht das Projekt? | `README.md` |
| Executive Summary? | `EXECUTIVE_SUMMARY.md` |
| Welche Dateien gibt es? | `PROJECT_STRUCTURE.md` |
| Schnelleinstieg? | `docs/QUICKSTART.md` |
| Theorie + API? | `docs/GEOMETRIC_QUANTIZATION_README.md` |
| Parallelisierung? | `docs/PHASE3_4_README.md` |
| Quick Commands? | `QUICK_REFERENCE.md` (diese Datei) |
| Paper selbst? | `main.tex` |

---

## 🔢 Wichtige Parameter anpassen

### N (Anzahl Koeffizienten)
**Datei**: Alle Haupt-Skripte
```python
# Für schnellere Tests:
n_max = 10_000    # Statt 100_000

# Für höhere Präzision:
n_max = 1_000_000 # Statt 100_000
```

### dt (Zeitschritt Hamiltonian)
**Datei**: `hamiltonian_physics.py`, `symplectic_integrator.py`
```python
# Für höhere Präzision (langsamer):
dt = 0.001  # Statt 0.01

# Für schnellere Tests (weniger genau):
dt = 0.1    # Statt 0.01
```

### chunk_size (Parallel Processing)
**Datei**: `parallel_psi.py`
```python
# Für mehr RAM:
chunk_size = 100_000  # Statt 50_000

# Für weniger RAM:
chunk_size = 10_000   # Statt 50_000
```

### r (Spektralparameter)
**Datei**: Alle Haupt-Skripte
```python
# Andere Maass-Form testen:
from src.lmfdb_reader import LMFDBReader
reader = LMFDBReader("data/lmfdb_maass_rigor.txt")
form = reader.get_form(index=1)  # Statt index=0
r = form.spectral_parameter
```

---

## 🎨 Plots anpassen

### DPI (Auflösung)
```python
# In visualization.py
plt.savefig(filename, dpi=300, bbox_inches='tight')
#                     ↑ Höher = bessere Qualität
```

### Figsize
```python
# In visualization.py
fig = plt.figure(figsize=(12, 10))
#                         ↑  Breite, Höhe in Inch
```

### Style
```python
# In visualization.py
plt.style.use('seaborn-v0_8-darkgrid')  # Andere Stile
# Alternativen: 'ggplot', 'fivethirtyeight', 'bmh'
```

---

## 💾 Caches löschen

### Primzahlen-Cache
```bash
rm data/primes_*.npy
# Beim nächsten Lauf werden neue generiert
```

### Python-Cache
```bash
find . -type d -name "__pycache__" -exec rm -rf {} +
find . -type f -name "*.pyc" -delete
```

### Alle Ergebnisse
```bash
rm -rf verification_results/*
rm -rf certificate_results/*
# WARNUNG: Löscht alle generierten Plots!
```

---

## 🔬 Für Forscher: Custom Analysis

### Eigene Test-Punkte für ψ(z)
```python
from src.parallel_psi import test_functional_equation

z_custom = 0.3 + 0.7j
result = test_functional_equation(z_custom, coeffs, r)
print(f"Error at z={z_custom}: {result['relative_error']}")
```

### Andere Euler-Polynome
```python
from src.euler_attractor import EulerAttractorAnalyzer

# Teste A=43 (Rabinowitsch)
analyzer = EulerAttractorAnalyzer(A=43)
data = analyzer.full_analysis()
print(f"Prime ratio: {data['prime_ratio']:.1%}")
```

### Eigene Hamiltonian-Trajektorien
```python
from src.hamiltonian_physics import HamiltonianEngine
from src.symplectic_integrator import SymplecticIntegrator

r = 9.533695
engine = HamiltonianEngine(r, use_paper_physics=True)
integrator = SymplecticIntegrator(engine)

traj = integrator.integrate(
    r0=6.4,         # Radius
    theta0=0.0,     # Winkel
    p_r0=0.1,       # Radial momentum
    p_theta0=1.0,   # Angular momentum
    t_max=100.0,
    dt=0.01
)

print(f"Energy error: {traj.energy_error:.2e}")
```

---

## ⚡ Performance-Tipps

### 1. Numba JIT ist KRITISCH
```bash
# Ohne Numba: N=1M in ~60 Sekunden
# Mit Numba: N=1M in ~0.5 Sekunden
# → 120x Speedup!
```

### 2. Multiprocessing nutzen
```python
# In parallel_psi.py
max_workers = None  # Nutzt alle CPU-Kerne
# Oder manuell:
max_workers = 4     # Für 4-Core CPU
```

### 3. Chunk Size optimieren
```python
# Zu groß → RAM-Problem
# Zu klein → Overhead
# Sweet spot: 50,000 für 16GB RAM
```

### 4. Cache nutzen
```python
# Primzahlen werden automatisch gecached in data/primes_*.npy
# Zweiter Lauf ist instant!
```

---

## 📞 Support

### Bei Problemen:
1. README.md lesen
2. QUICK_REFERENCE.md (diese Datei) checken
3. Logs prüfen (Terminal-Output)
4. Issue auf GitHub erstellen

### Bei Fragen zur Theorie:
- Siehe `main.tex` (Das Paper)
- Siehe `docs/GEOMETRIC_QUANTIZATION_README.md`

---

**Last Updated**: 2026-01-31
**Quick Reference Version**: 1.0.0
