from ghpythonlib.componentbase import executingcomponent as component
import Grasshopper, GhPython
import System
import Rhino
import rhinoscriptsyntax as rs

class MyComponent(component):
    
    def RunScript(self,
            name,
            thickness,
            conductivity,
            density,
            specific_heat,
            roughness,
            thermal_absorptance,
            solar_absorptance,
            visible_absorptance,
            temp_coeff,
            temperature_list,
            enthalpy_list):
        # Grasshopper Python Component for PCM Material Definition
        
        # Import Honeybee modules
        try:
            from honeybee.typing import clean_ep_string
        except ImportError as e:
            raise ImportError('\nFailed to import honeybee:\n\t' + str(e))
        try:
            from honeybee_energy.material.opaque import EnergyMaterial
        except ImportError as e:
            raise ImportError('\nFailed to import honeybee_energy:\n\t' + str(e))
        
        # Validate required inputs and build detailed messages
        missing = []
        error_messages = []
        if name is None:
            missing.append("name")
            error_messages.append("Input 'name' (material name) is missing.")
        if thickness is None:
            missing.append("thickness")
            error_messages.append("Input 'thickness' is missing.")
        if conductivity is None:
            missing.append("conductivity")
            error_messages.append("Input 'conductivity' is missing.")
        if density is None:
            missing.append("density")
            error_messages.append("Input 'density' is missing.")
        if specific_heat is None:
            missing.append("specific_heat")
            error_messages.append("Input 'specific_heat' is missing.")
        if temp_coeff is None:
            missing.append("temp_coeff")
            error_messages.append("Input 'temp_coeff' (temperature coefficient) is missing.")
        if not temperature_list:
            missing.append("temperature_list")
            error_messages.append("Input 'temperature_list' is empty or missing.")
        if not enthalpy_list:
            missing.append("enthalpy_list")
            error_messages.append("Input 'enthalpy_list' is empty or missing.")
        if missing:
            raise ValueError("\n" + "\n".join(error_messages))
        
        # Set default values for optional inputs
        roughness = "MediumRough" if roughness is None else roughness
        thermal_absorptance = 0.9 if thermal_absorptance is None else thermal_absorptance
        solar_absorptance = 0.7 if solar_absorptance is None else solar_absorptance
        visible_absorptance = solar_absorptance if visible_absorptance is None else visible_absorptance
        
        # Clean the material name
        clean_name = clean_ep_string(name)
        
        # Create the Honeybee EnergyMaterial
        material_def_out = EnergyMaterial(
            clean_name,
            thickness,
            conductivity,
            density,
            specific_heat,
            roughness,
            thermal_absorptance,
            solar_absorptance,
            visible_absorptance
        )
        
        # Convert panel input strings to list if needed
        if isinstance(temperature_list, str):
            temperature_list = temperature_list.strip().splitlines()
        if isinstance(enthalpy_list, str):
            enthalpy_list = enthalpy_list.strip().splitlines()
        
        # Convert to float values
        try:
            temperature_list = [float(str(t).strip()) for t in temperature_list if str(t).strip() not in ["", "."]]
            enthalpy_list = [float(str(h).strip()) for h in enthalpy_list if str(h).strip() not in ["", "."]]
        except Exception as e:
            raise ValueError("Ensure all values in temperature_list and enthalpy_list are numbers. Details: " + str(e))
        
        # Format helper to avoid unnecessary trailing zeros
        def fmt(value, digits=6):
            return "%.*g" % (digits, value)
        
        # Constructing the Phase Change definition
        phase_change_def = """MaterialProperty:PhaseChange,
          {0},  !- Name
          {1},           !- Temperature coefficient, thermal conductivity (W/m K2)""".format(name, fmt(temp_coeff))
        
        # Add temperature and enthalpy pairs
        for i, (temp, enth) in enumerate(zip(temperature_list, enthalpy_list)):
            sep = "," if i < len(temperature_list) - 1 else ";"
            temp_str = fmt(temp, 4)
            enth_str = fmt(enth, 4)
            padding = " " * (13 - len(temp_str))
            phase_change_def += (
                "\n  " + temp_str + "," + padding + "!- Temperature {C}"
                "\n  " + enth_str + sep + "           !- Enthalpy at " + temp_str + "C {J/kg}"
            )
        
        # Outputs
        phase_change_def_out = phase_change_def.strip()
        
        # return outputs if you have them; here I try it for you:
        return (material_def_out, phase_change_def_out)