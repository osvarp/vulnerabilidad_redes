from dataclasses import dataclass
from typing import Callable


@dataclass
class ModelConfig:
    """
    This data class is meant to keep all the configuration constants for the
    vulnerability model.
    """

    #########################################################################
    ########## constantes asumiendo agua para 3 dias, 15L por dia ###########
    #########################################################################

    # Logistics constants
    tons_per_truck: float = 28.0  # toneladas por camión
    cost_per_ton_per_km: float = 0.5  # USD per ton per km
    persons_per_truck: float = 28000 / 45  # personas beneficiadas por camión
    truck_car_equivalence: float = 2.5  # autos por camión

    # Economic constants
    usd_to_pesos: float = 4366.47  # pesos por dólar (as of 2024-12-10)
    vstv: float = 9000 / usd_to_pesos  # Valor Subjetivo Tiempo Viaje (USD/hour)

    # BPR function constants
    alpha: float = 0.15
    beta: int = 4

    # Deprivation function parameters
    deprivation_a: float = 0.0216255
    deprivation_b: float = 0.052425
    deprivation_c: float = 0.8272

    @property
    def deprivation_function(self) -> Callable[[float], float]:
        """
        Returns the deprivation function
            DF:Time -> $/Person

        In this case
            DF(t) = (a*t² + b*t + c)*Und
        Where Und is the units of water as in this case
            (a*t² + b*t + c) = $/(Person*Liter)
        """
        return (
            lambda t: (
                self.deprivation_a * t**2 + self.deprivation_b * t + self.deprivation_c
            )
            * 45
        )

    def validate(self) -> None:
        """
        Validate configuration values. Just following best practice, may be not needed
        for this project.
        """
        assert self.tons_per_truck > 0, "tons_per_truck must be positive"
        assert self.cost_per_ton_per_km > 0, "cost_per_ton_per_km must be positive"
