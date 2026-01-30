"""
Hamiltonian Physics Engine for Twisted Hyperbolic Manifolds.

Implements the exact physics from "Geometric Quantization of Arithmetic"
by Noah Raupold (main.tex).

The manifold is defined by the embedding z(r) = -1/r, creating a
hyperbolic funnel with metric:
    g_rr = 1 + 1/r⁴,  g_θθ = r²

The Hamiltonian (Eq. 5 from paper):
    H = p_r²/(2M_r) + L²/(2r²)
where M_r = 1 + 1/r⁴ is the metric mass term.

The effective potential (Eq. 6):
    V_eff(r) = L²/(2r²) - V_geom(r)

The Euler attractor n² + n + 41 represents the ground state.
"""

import numpy as np
from scipy.integrate import odeint, solve_ivp
from typing import Tuple, List, Callable, Optional
from dataclasses import dataclass


@dataclass
class TrajectoryData:
    """Data structure for a classical trajectory."""
    t: np.ndarray  # Time points
    r: np.ndarray  # Radial coordinate
    theta: np.ndarray  # Angular coordinate
    p_r: np.ndarray  # Radial momentum
    p_theta: np.ndarray  # Angular momentum
    energy: np.ndarray  # Total energy at each time
    stable: bool  # Whether trajectory is stable


class HamiltonianEngine:
    """
    Engine for simulating Hamiltonian dynamics on twisted hyperbolic manifolds.

    The potential V(r) ~ -1/r arises from the geometric quantization
    of the hyperbolic plane, connecting classical geodesic flow to
    quantum Maass waveforms.
    """

    def __init__(
        self,
        spectral_parameter: float,
        use_paper_physics: bool = True
    ):
        """
        Initialize Hamiltonian engine.

        Parameters:
        -----------
        spectral_parameter : float
            The spectral parameter r from Maass form (eigenvalue = 1/4 + r²)
        use_paper_physics : bool
            If True, use exact formulas from main.tex (default)
        """
        self.r_param = spectral_parameter
        self.R = 0.25 + spectral_parameter**2  # Eigenvalue
        self.use_paper_physics = use_paper_physics

    def metric_mass_term(self, r: float) -> float:
        """
        Compute metric mass term M_r from the twisted manifold.

        From paper (line 258): M_r = 1 + 1/r⁴

        This arises from the metric g_rr = 1 + (dz/dr)² where z = -1/r.

        Parameters:
        -----------
        r : float
            Radial coordinate

        Returns:
        --------
        float
            Metric mass term
        """
        if r <= 0:
            return np.inf
        return 1.0 + 1.0 / (r**4)

    def geometric_potential(self, r: float) -> float:
        """
        Geometric potential from the hyperbolic funnel embedding z = -1/r.

        The embedding creates an attractive well that confines trajectories.

        Parameters:
        -----------
        r : float
            Radial coordinate

        Returns:
        --------
        float
            Geometric potential
        """
        if r <= 0:
            return np.inf
        # The 1/r⁴ term in the metric acts as an effective potential
        # This is implicit in the Hamiltonian via the metric mass term
        return 0.0  # Encoded in metric, not as explicit potential

    def effective_potential(self, r: float, L: float) -> float:
        """
        Compute effective potential V_eff(r) = L²/(2r²).

        From paper (Eq. 6): The centrifugal barrier combined with
        the geometric potential creates a valley for stable orbits.

        Parameters:
        -----------
        r : float
            Radial coordinate
        L : float
            Angular momentum

        Returns:
        --------
        float
            Effective potential
        """
        if r <= 0:
            return np.inf
        return L**2 / (2 * r**2)

    def hamiltonian(
        self,
        r: float,
        p_r: float,
        p_theta: float
    ) -> float:
        """
        Compute total Hamiltonian from paper (Eq. 5).

        H = p_r²/(2M_r) + L²/(2r²)

        where M_r = 1 + 1/r⁴ is the metric mass term from g_rr.

        Parameters:
        -----------
        r : float
            Radial coordinate
        p_r : float
            Radial momentum
        p_theta : float
            Angular momentum L (conserved)

        Returns:
        --------
        float
            Total energy
        """
        if r <= 0:
            return np.inf

        M_r = self.metric_mass_term(r)

        # Radial kinetic energy (modified by metric)
        T_r = p_r**2 / (2 * M_r)

        # Angular kinetic energy (centrifugal barrier)
        T_theta = p_theta**2 / (2 * r**2)

        return T_r + T_theta

    def equations_of_motion(
        self,
        t: float,
        state: np.ndarray
    ) -> np.ndarray:
        """
        Hamilton's equations of motion from paper (Appendix, lines 255-269).

        Exact equations from main.tex:
        1. dr/dt = p_r / M_r
        2. dθ/dt = p_θ / r²
        3. dp_r/dt = (2 p_r²)/(r⁵ M_r²) - p_θ²/r³
        4. dp_θ/dt = 0 (conserved)

        where M_r = 1 + 1/r⁴

        Parameters:
        -----------
        t : float
            Time
        state : array [r, theta, p_r, p_theta]
            Current state

        Returns:
        --------
        array
            Time derivatives [dr/dt, dtheta/dt, dp_r/dt, dp_theta/dt]
        """
        r, theta, p_r, p_theta = state

        if r <= 1e-10:
            r = 1e-10  # Prevent singularity

        # Metric mass term
        M_r = 1.0 + 1.0 / (r**4)

        # 1. dr/dt (paper line 261)
        dr_dt = p_r / M_r

        # 2. dtheta/dt (paper line 263)
        dtheta_dt = p_theta / (r**2)

        # 3. dpr/dt - Force gradient (paper lines 265-267)
        term1 = (2.0 * p_r**2) / (r**5 * M_r**2)  # Metric curvature force
        term2 = - (p_theta**2) / (r**3)            # Centrifugal force
        dpr_dt = term1 + term2

        # 4. dp_theta/dt (paper line 269)
        dptheta_dt = 0.0  # Angular momentum conserved

        return np.array([dr_dt, dtheta_dt, dpr_dt, dptheta_dt])

    def integrate_trajectory(
        self,
        r0: float,
        theta0: float,
        p_r0: float,
        p_theta0: float,
        t_max: float = 100.0,
        n_points: int = 1000
    ) -> TrajectoryData:
        """
        Integrate trajectory using Hamilton's equations.

        Parameters:
        -----------
        r0 : float
            Initial radial position
        theta0 : float
            Initial angle
        p_r0 : float
            Initial radial momentum
        p_theta0 : float
            Initial angular momentum
        t_max : float
            Integration time
        n_points : int
            Number of time points

        Returns:
        --------
        TrajectoryData
            Complete trajectory data
        """
        # Initial state
        state0 = np.array([r0, theta0, p_r0, p_theta0])

        # Time points
        t_span = (0, t_max)
        t_eval = np.linspace(0, t_max, n_points)

        # Integrate
        solution = solve_ivp(
            self.equations_of_motion,
            t_span,
            state0,
            t_eval=t_eval,
            method='DOP853',  # High-order Runge-Kutta
            rtol=1e-9,
            atol=1e-12
        )

        r = solution.y[0]
        theta = solution.y[1]
        p_r = solution.y[2]
        p_theta = solution.y[3]
        t = solution.t

        # Compute energy at each point (should be conserved)
        energy = np.array([self.hamiltonian(r[i], p_r[i], p_theta[i])
                          for i in range(len(t))])

        # Check stability (energy conservation)
        energy_variation = np.std(energy) / np.abs(np.mean(energy))
        stable = energy_variation < 0.01  # 1% tolerance

        return TrajectoryData(
            t=t,
            r=r,
            theta=theta,
            p_r=p_r,
            p_theta=p_theta,
            energy=energy,
            stable=stable
        )

    def compute_phase_space_orbit(
        self,
        energy: float,
        angular_momentum: float,
        n_points: int = 1000
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Compute phase space orbit (r, p_r) for given E and L.

        From energy conservation:
        E = p_r²/2 + L²/(2r²) + V(r)
        => p_r = ±√(2E - L²/r² - 2V(r))

        Parameters:
        -----------
        energy : float
            Total energy
        angular_momentum : float
            Angular momentum L = p_θ
        n_points : int
            Number of points

        Returns:
        --------
        tuple
            (r_values, p_r_values) arrays
        """
        # Find turning points (where p_r = 0)
        # E = L²/(2r²) + V(r)

        # Effective potential
        def V_eff(r):
            if r <= 0:
                return np.inf
            return angular_momentum**2 / (2 * r**2) + self.potential(r)

        # Find r_min and r_max by scanning
        r_scan = np.logspace(-1, 2, 10000)
        V_eff_scan = np.array([V_eff(r) for r in r_scan])

        valid_r = r_scan[V_eff_scan < energy]

        if len(valid_r) == 0:
            # No classical motion possible
            return np.array([]), np.array([])

        r_min = np.min(valid_r)
        r_max = np.max(valid_r)

        # Sample r values between turning points
        r_values = np.linspace(r_min, r_max, n_points)

        # Compute p_r from energy conservation
        p_r_values = np.zeros(2 * n_points)
        r_orbit = np.zeros(2 * n_points)

        for i, r in enumerate(r_values):
            p_r_squared = 2 * (energy - V_eff(r))
            if p_r_squared < 0:
                p_r = 0
            else:
                p_r = np.sqrt(p_r_squared)

            # Store both positive and negative p_r
            r_orbit[i] = r
            p_r_values[i] = p_r
            r_orbit[n_points + i] = r_values[-(i+1)]
            p_r_values[n_points + i] = -p_r

        return r_orbit, p_r_values

    def analyze_stability(
        self,
        r0_values: List[float],
        energy: float,
        t_max: float = 100.0
    ) -> List[bool]:
        """
        Analyze stability for multiple initial conditions.

        Parameters:
        -----------
        r0_values : list
            Initial radial positions
        energy : float
            Total energy
        t_max : float
            Integration time

        Returns:
        --------
        list of bool
            Stability for each initial condition
        """
        stability = []

        for r0 in r0_values:
            # Choose initial momentum to match energy
            # E = p_r0²/2 + V(r0), so p_r0 = sqrt(2(E - V(r0)))
            V0 = self.potential(r0)
            if E - V0 < 0:
                stability.append(False)
                continue

            p_r0 = np.sqrt(2 * (energy - V0))

            trajectory = self.integrate_trajectory(
                r0=r0,
                theta0=0.0,
                p_r0=p_r0,
                p_theta0=0.0,  # Zero angular momentum
                t_max=t_max,
                n_points=100
            )

            stability.append(trajectory.stable)

        return stability


def compute_semiclassical_spectrum(
    potential_func: Callable[[float], float],
    r_min: float,
    r_max: float,
    n_max: int = 100
) -> np.ndarray:
    """
    Compute semiclassical (WKB) energy eigenvalues.

    Uses the Bohr-Sommerfeld quantization condition:
    ∫ p(r) dr = 2π(n + 1/2)

    where p(r) = √(2(E - V(r)))

    Parameters:
    -----------
    potential_func : callable
        Potential function V(r)
    r_min : float
        Minimum radius
    r_max : float
        Maximum radius
    n_max : int
        Maximum quantum number

    Returns:
    --------
    array
        Energy eigenvalues
    """
    from scipy.integrate import quad

    eigenvalues = []

    for n in range(n_max):
        # Target action
        target_action = 2 * np.pi * (n + 0.5)

        # Find energy E such that ∫√(2(E-V)) dr = target_action
        def action(E):
            if E < potential_func(r_min):
                return 0

            integrand = lambda r: np.sqrt(2 * max(0, E - potential_func(r)))
            result, _ = quad(integrand, r_min, r_max, limit=100)
            return result

        # Binary search for correct energy
        E_min = potential_func(r_min)
        E_max = 10 * n  # Guess

        for _ in range(50):  # Binary search iterations
            E_mid = (E_min + E_max) / 2
            action_mid = action(E_mid)

            if action_mid < target_action:
                E_min = E_mid
            else:
                E_max = E_mid

        eigenvalues.append((E_min + E_max) / 2)

    return np.array(eigenvalues)


if __name__ == "__main__":
    # Test Hamiltonian engine with paper physics
    print("Testing Hamiltonian Physics Engine (Paper Formulas)")
    print("=" * 60)

    # First eigenvalue from LMFDB (from paper)
    r_param = 9.533695261353557
    engine = HamiltonianEngine(r_param, use_paper_physics=True)

    print(f"\nSpectral parameter: r = {r_param}")
    print(f"Eigenvalue: R = 1/4 + r² = {engine.R:.6f}")

    # Test metric mass term
    r_test = 2.0
    M_r = engine.metric_mass_term(r_test)
    print(f"\nMetric mass term at r={r_test}: M_r = {M_r:.6f}")
    print(f"  (Expected: 1 + 1/{r_test}⁴ = {1 + 1/r_test**4:.6f})")

    # Test trajectory with initial conditions
    print("\nIntegrating trajectory...")
    traj = engine.integrate_trajectory(
        r0=6.4,  # Near √41 ≈ 6.4 (Euler ground state)
        theta0=0.0,
        p_r0=0.1,
        p_theta0=1.0,
        t_max=100.0,
        n_points=1000
    )

    print(f"  Stable: {traj.stable}")
    print(f"  Energy variation: {np.std(traj.energy):.6e}")
    print(f"  Mean energy: {np.mean(traj.energy):.6f}")
    print(f"  Mean radius: {np.mean(traj.r):.6f}")
    print(f"  Radius std: {np.std(traj.r):.6f}")

    print("\n" + "=" * 60)
    print("Engine test completed!")
