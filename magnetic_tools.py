# https://www.allaboutcircuits.com/technical-articles/understanding-inductors-with-gapped-cores/
# https://www.e-magnetica.pl/doku.php/calculator/inductance_of_gapped_inductor
# https://www.e-magnetica.pl/doku.php/al_value
# https://www.e-magnetica.pl/doku.php/Effective_magnetic_permeability
# https://www.e-magnetica.pl/doku.php/calculators

import math
import fire
from dataclasses import dataclass


@dataclass
class FerriteCore:
    name: str
    le_mm: float  # Effective magnetic path length (mm)
    Ae_mm2: float  # Effective cross-sectional area (mm^2)
    Amin_mm2: float  # Minimum cross-sectional area (mm^2)
    Ve_mm3: float  # Effective volume (mm^3)
    coil_area_mm2: float = None  # Winding area (AN)
    coil_length_mm: float = None  # Average turn length (lN)
    coil_AR: float = None  # Resistance factor (AR)
    notes: str = None  # Extra info


PERMEABILITY_OF_FREE_SPACE = 4 * math.pi * 1e-7
RESISTIVITY_OF_COPPER = 1.68e-8  # Ω/m


def transformer_turns_from_core_specs_and_voltage(
    nominal_input_voltage: float,
    saturation_flux_density_mt: float,
    core_cross_sectional_area_mm2: float,
    frequency: float,
) -> int:
    """Calculate required primary turns for sine and square wave excitation based on core specs and voltage."""

    # Convert to SI
    core_cross_sectional_area_m2 = core_cross_sectional_area_mm2 / 1e6
    saturation_flux_density_t = saturation_flux_density_mt / 1e3

    primary_turns_square = nominal_input_voltage / (
        4 * frequency * saturation_flux_density_t * core_cross_sectional_area_m2
    )  # Square wave
    primary_turns_sine = nominal_input_voltage / (
        2
        * math.pi
        * frequency
        * saturation_flux_density_t
        * core_cross_sectional_area_m2
    )  # Sine wave
    # for rms use 4.44

    primary_turns_sine = round(primary_turns_sine)
    primary_turns_square = round(primary_turns_square)

    print(
        f"\nPrimary turns, SINE: {primary_turns_sine}, SQUARE: {primary_turns_square}\n"
    )
    return primary_turns_sine, primary_turns_square


def inductance_from_core_specs_and_turns(
    core_magnetic_path_length_mm: float,
    core_cross_sectional_area_mm2: float,
    core_material_relative_permeability: float,
    saturation_flux_density_mt: float,
    gap_mm: float,
    turns: int,
) -> None:
    """Compute inductance and saturation current of a gapped core inductor given geometry, material, and turns."""

    # https://www.allaboutcircuits.com/technical-articles/understanding-inductors-with-gapped-cores/
    # https://www.we-online.com/files/pdf1/webinar_inductorcalculation_eng.pdf
    # Convert to SI
    core_cross_sectional_area_m2 = core_cross_sectional_area_mm2 / 1e6
    core_magnetic_path_length_m = core_magnetic_path_length_mm / 1e3
    saturation_flux_density_t = saturation_flux_density_mt / 1e3
    gap_m = gap_mm / 1e3

    core_base_reluctance = core_magnetic_path_length_m / (
        PERMEABILITY_OF_FREE_SPACE
        * core_material_relative_permeability
        * core_cross_sectional_area_m2
    )

    gap_reluctance = gap_m / (PERMEABILITY_OF_FREE_SPACE * core_cross_sectional_area_m2)

    combined_reluctance = core_base_reluctance + gap_reluctance

    inductance = (turns**2 / combined_reluctance) * 1e6

    saturation_current = (
        (saturation_flux_density_t * core_cross_sectional_area_m2) / turns
    ) * combined_reluctance

    print(f"Inductance {inductance:.3f} μH")
    print(f"Saturation current {saturation_current:.3f} A\n")

    return inductance, saturation_current


def wire_resistance_from_wire_specs_and_turns(
    wire_diameter_mm: float,
    wire_length_m: float,
    material_resistivity: float = RESISTIVITY_OF_COPPER,
) -> None:
    """Calculate resistance of a wire based on diameter, length, and material resistivity."""
    wire_diameter_m = wire_diameter_mm / 1e3

    wire_area_m2 = math.pi * (wire_diameter_m / 2) ** 2
    wire_resistance = (material_resistivity * wire_length_m) / wire_area_m2

    print(f"Wire resistance: {wire_resistance:.3f}Ω")


def skin_depth_for_given_frequency(
    frequency: float,
    material_resistivity: float = RESISTIVITY_OF_COPPER,
    relative_permeability: float = 1,
) -> float:
    """Determine skin depth and maximum usable wire diameter at a given frequency."""
    skin_depth_m = math.sqrt(
        material_resistivity
        / (math.pi * frequency * relative_permeability * PERMEABILITY_OF_FREE_SPACE)
    )
    skin_depth_mm = skin_depth_m * 1e3
    print(f"Skin depth {skin_depth_mm:.5f} mm")
    print(f"Largest wire diameter {(skin_depth_mm * 2):.5f} mm")
    return skin_depth_mm


def resistance_of_conductor(
    length_mm: float,
    cross_sectional_area_mm2: float,
    material_resistivity: float = RESISTIVITY_OF_COPPER,
) -> float:
    """Calculate resistance of a conductor from its length, cross-sectional area, and resistivity."""
    length_m = length_mm * 1e-3
    cross_sectional_area_m2 = cross_sectional_area_mm2 * 1e-6
    conductor_resistance = (material_resistivity * length_m) / cross_sectional_area_m2
    conductor_resistance_mohms = conductor_resistance * 1e3
    print(f"Conductor_resistance {conductor_resistance_mohms:.5f} mΩ")
    return conductor_resistance


def power_loss_of_rectangular_conductor(
    current: float,
    length_mm: float,
    width_mm: float,
    thickness_mm: float,
    material_resistivity: float = RESISTIVITY_OF_COPPER,
) -> float:
    """Estimate I²R power loss in a rectangular conductor given dimensions and current."""
    cross_sectional_area_mm2 = width_mm * thickness_mm
    print(f"Cross sectional area {cross_sectional_area_mm2:.2f} mm2")
    conductor_resistance = resistance_of_conductor(
        length_mm, cross_sectional_area_mm2, material_resistivity
    )

    power_loss = current**2 * conductor_resistance
    print(f"Power loss {power_loss} W")
    return power_loss


def power_loss_of_circular_conductor(
    current: float,
    length_mm: float,
    diameter_mm: float,
    material_resistivity: float = RESISTIVITY_OF_COPPER,
) -> float:
    """Estimate I²R power loss in a circular conductor given diameter, length, and current."""
    cross_sectional_area_mm2 = math.pi * ((diameter_mm / 2) ** 2)
    print(f"Cross sectional area {cross_sectional_area_mm2:.2f} mm2")
    conductor_resistance = resistance_of_conductor(
        length_mm, cross_sectional_area_mm2, material_resistivity
    )

    power_loss = current**2 * conductor_resistance
    print(f"Power loss {power_loss} W")
    return power_loss


def buck_minimum_inductance(
    input_voltage: float,
    output_voltage: float,
    switch_frequency: float,
    current_ripple: float,
) -> float:
    """Calculate minimum inductance required for a buck converter to limit current ripple."""
    duty_cycle = output_voltage / input_voltage
    inductance = ((input_voltage - output_voltage) * duty_cycle) / (
        switch_frequency * current_ripple
    )
    inductance_uh = inductance * 1e6

    print(f"Duty {duty_cycle * 100} %, Inductance {inductance_uh:.2f} μH")
    return inductance


def boost_minimum_inductance(
    input_voltage: float,
    output_voltage: float,
    switch_frequency: float,
    current_ripple: float,
) -> float:
    """Calculate minimum inductance required for a boost converter to limit current ripple."""
    duty_cycle = 1 - (input_voltage / output_voltage)
    inductance = (output_voltage * (1 - duty_cycle) ** 2 * duty_cycle) / (
        switch_frequency * current_ripple
    )
    inductance_uh = inductance * 1e6

    print(f"Duty {duty_cycle * 100} %, Inductance {inductance_uh:.2f} μH")
    return inductance


def secondary_turn_to_get_voltage(
    primary_turns: int, primary_voltage: float, secondary_voltage: float
) -> int:
    """Compute required secondary turns to achieve desired voltage based on turns ratio."""
    turns_ratio = secondary_voltage / primary_voltage
    print(f"Turns ratio {turns_ratio:.2f}")

    secondary_turns = turns_ratio * primary_turns
    print(f"Secondary turns {secondary_turns:.2f}")
    return secondary_turns


def buck_boost_converter_duty_cycle(
    input_voltage: float, output_voltage: float
) -> float:
    return output_voltage / (output_voltage + input_voltage)


def buck_boost_converter_minimum_inductance(
    input_voltage: float,
    output_voltage: float,
    switching_freq: float,
    output_current: float,
) -> float:
    duty_cycle = -buck_boost_converter_duty_cycle(input_voltage, output_voltage)
    ripple_current = output_current / (1 - duty_cycle)

    inductance = (input_voltage * duty_cycle) / switching_freq * ripple_current
    inductance_uh = inductance * 1e6
    print(f"Duty {duty_cycle * 100} %, Inductance {inductance_uh:.2f} μH")
    return inductance

def capacitance_ripple(
    ripple_voltage: float, average_current: float, switching_frequency: float
) -> float:
    # I = C (dv / dt)
    capacitance = average_current / (ripple_voltage * switching_frequency)
    print(f"Min capacitance {capacitance * 1e6} uF to get a ripple of {ripple_voltage} V")

    return capacitance


# Data sheet core info
# http://tdk-electronics.tdk.com/inf/80/db/fer/e_10_5_5_5.pdf
# https://www.tdk-electronics.tdk.com/inf/80/db/fer/rm_8.pdf
# https://product.tdk.com/system/files/dam/doc/product/ferrite/ferrite/ferrite-core/data_sheet/80/db/fer/e_55_28_25.pdf
# https://www.tdk-electronics.tdk.com/inf/80/db/fer/rm_14.pdf

# Core material info
# https://www.tdk-electronics.tdk.com/download/528882/990c299b916e9f3eb7e44ad563b7f0b9/pdf-n87.pdf
# https://product.tdk.com/en/system/files/dam/doc/product/ferrite/ferrite/ferrite-core/catalog/ferrite_mn-zn_material_characteristics_en.pdf


E10_5_5_5 = FerriteCore(
    name="E10/5.5/5",
    le_mm=26.3,
    Ae_mm2=10.9,
    Amin_mm2=10.4,
    Ve_mm3=287,
    notes="Compact E core, winding area not specified",
)

RM8 = FerriteCore(
    name="RM8",
    le_mm=38,
    Ae_mm2=64,
    Amin_mm2=55,
    Ve_mm3=2430,
    coil_area_mm2=30,  # Example coil former section
    coil_length_mm=42,
    coil_AR=47,
    notes="Data for ungapped RM8 without center hole",
)

E55_28_25 = FerriteCore(
    name="E55/28/25",
    le_mm=124,
    Ae_mm2=420,
    Amin_mm2=420,
    Ve_mm3=52100,
    coil_area_mm2=290,
    coil_length_mm=140,
    coil_AR=19.5,
    notes="Large E core, suitable for power transformers",
)

RM14 = FerriteCore(
    name="RM14",
    le_mm=70,
    Ae_mm2=200,
    Amin_mm2=170,
    Ve_mm3=14000,
    coil_area_mm2=107,
    coil_length_mm=71.5,
    coil_AR=23,
    notes="Optimized RM core for power applications",
)

GREEN_TOROID = FerriteCore(
    name="GREEN_TOROID", Ae_mm2=15 * 10, le_mm=None, Amin_mm2=None, Ve_mm3=None
)

# https://www.aliexpress.com/item/1005001647497886.html?spm=a2g0o.order_list.order_list_main.105.34661802PpRShO
SMALL_GREEN_TOROID = FerriteCore(
    name="GREEN_TOROID", Ae_mm2=((8.3 - 3.8)/2) * 4.2, le_mm=None, Amin_mm2=None, Ve_mm3=None
)

if __name__ == "__main__":
    fire.Fire()


# def flyback_test():
#     output_voltage = 12
#     min_input_voltage = 300
#     max_input_voltage = 340
#     min_output_power = 1
#     output_current = 1
#     switching_freq = 40e3

#     turns_ratio = output_voltage / math.sqrt(min_input_voltage * max_input_voltage)
#     duty_cycle = buck_boost_converter_duty_cycle(
#         turns_ratio * min_input_voltage, output_voltage
#     )
#     ripple_current = 0.3
#     inductance = (max_input_voltage * duty_cycle) / switching_freq * ripple_current
#     inductance_uh = inductance * 1e6
#     print(
#         f"Duty {duty_cycle * 100:.2f} %, Inductance {inductance_uh:.2f} μH, Ripple current {ripple_current:.2f} A, Turns ratio {turns_ratio}"
#     )

#     critical_inductance = (
#         (output_voltage**2) / (2 * min_output_power * switching_freq)
#     ) * (1 / (turns_ratio + (output_voltage / max_input_voltage))) ** 2

#     print(critical_inductance)

# https://www.qrz.lt/ly1gp/amidon.html
# ((8.3 - 3.8)/2) * 4.2


    # boost_minimum_inductance(10, 20, 60e3, .2*4.5)
    # capacitance_ripple(1, 1500 / 12, 10e3)
    # capacitance_ripple(.1, 10, 60e3)
    # capacitance_ripple(.1, 4.5, 60e3)

    # # flyback_test()
    # # # core_area = 31
    # # # core_path_length = 28.6
    # # core_area = 420
    # # # print(core_area)
    # # # input_voltage_max = 14
    # # # input_voltage_min = 12
    # # # freq = 30e3
    # # # boost_minimum_inductance(12, 20, 60e3, 1)
    # sine, square = calculate_transformer_turns_from_core_specs_and_voltage(
    #     5, 50, SMALL_GREEN_TOROID.Ae_mm2, 400e3
    # )

    # calculate_inductance_from_core_specs_and_turns(RM8.le_mm, RM8.Amin_mm2, 3860, 200, 5, 70)

    # capacitance_ripple(.1, 4, 50e3)

    # print(square)

    # secondary_turn_to_get_voltage(square, 5, 35)
    # secondary_turn_to_get_voltage(square, 5, 6)

    # calculate_skin_depth_for_given_frequency(freq)
    # # # power_loss_of_rectangular_conductor(200, 50, 34, .75)

    # power_loss_of_circular_conductor(.2, 8, .2)
    # # calculate_inductance_from_core_specs_and_turns(core_path_length, core_area, 3860, 200, 0.1, 12)
    # # calculate_wire_resistance_from_core_specs_and_turns()

    # boost_minimum_inductance(10, 20, 50e3, 1)

    # boost_minimum_inductance(10, )

    # calculate_inductance_from_core_specs_and_turns(
    #     RM8.le_mm, RM8.Amin_mm2, 3860, 200, .2, 60
    # )

    # sine, square = calculate_transformer_turns_from_core_specs_and_voltage(
    #     16, 250, core_area, 50e3
    # )

    # calculate_skin_depth_for_given_frequency(50e3)
    # secondary_turn_to_get_voltage(square * 2, 10, 20)
    # power_loss_of_rectangular_conductor()
