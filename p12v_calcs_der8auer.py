#!/usr/bin/env python3
import math
import sys

# ---------   USER PARAMETERS ----------------------------------------------
#csv_num_dec = 3 #decimal points for calculatged values put in csv file
power_vrm = 600 #total load power consumed
volt_psu = 12 #voltage at PSU


#assume 13mohm / meter copper wire resistance
#assume nominal 3mohm pin resistance
# half meter is about 6mohm + 3mohm

#r matrix with wire and pin components separate
r_path_comp_matrix1 = [
        { "r_wire": [0.006, 0.006, 0.006, 0.006, 0.006, 0.006], "r_pin": [0.003, 0.003, 0.003, 0.003, 0.003, 0.003]}, #good pins
        { "r_wire": [0.006, 0.006, 0.006, 0.006, 0.006, 0.006], "r_pin": [0.030, 0.003, 0.003, 0.003, 0.003, 0.003]}, #1 pin  30mohms
        { "r_wire": [0.006, 0.006, 0.006, 0.006, 0.006, 0.006], "r_pin": [0.030, 0.030, 0.003, 0.003, 0.003, 0.003]}, #2 pins 30mohms
        { "r_wire": [0.006, 0.006, 0.006, 0.006, 0.006, 0.006], "r_pin": [0.030, 0.030, 0.030, 0.030, 0.003, 0.003]}, #4 pins 30mohms
        { "r_wire": [0.006, 0.006, 0.006, 0.006, 0.006, 0.006], "r_pin": [0.120, 0.003, 0.003, 0.003, 0.003, 0.003]}, #1 pin 120mohms
        { "r_wire": [0.006, 0.006, 0.006, 0.006, 0.006, 0.006], "r_pin": [0.120, 0.120, 0.003, 0.003, 0.003, 0.003]}, #2 pins 120mohms
        { "r_wire": [0.006, 0.006, 0.006, 0.006, 0.006, 0.006], "r_pin": [0.120, 0.120, 0.120, 0.120, 0.003, 0.003]}, #4 pins 120mohms
        { "r_wire": [0.006, 0.006, 0.006, 0.006, 0.006, 0.006], "r_pin": [0.014, 0.229, 0.088, 0.037, 0.053, 0.154]}, # rough estimate of der8auer's youtube thermal camera video
]


#construct r_path_comp_matrix2 so thats its the same matrix1
#however add extra resistance in the wire to simulate added passive
#resistance for current balancing purposes
r_passive_additional = 0.001

# ---------  END USER PARAMETERS ----------------------------------------------




r_path_comp_matrix2 = [
        {key: [x+ r_passive_additional for x in values] if key == "r_wire" else values[:] for key, values in row.items()}
    for row in r_path_comp_matrix1
]



#construct r_path_matrix1 as combined resistances from r_wire and r_pin, 
#afterwards we can easily calculate power for each individually
r_path_matrix1 = [
        [sum(values) for values in zip( *row.values())]
        for row in r_path_comp_matrix1
]

r_path_matrix2 = [
        [sum(values) for values in zip( *row.values())]
        for row in r_path_comp_matrix2
]


#quadratic solution , the larger of the 2 solutions
def quadratic_equation_larger( a, b, c):
    # (-b + sqrt( b**2-4ac)) / 2a
    return (-b + math.sqrt( b**2-4*a*c)) / (2*a)

#quadratic solution , the smaller of the 2 solutions
def quadratic_equation_smaller( a, b, c):
    return (-b - math.sqrt( b**2-4*a*c)) / (2*a)

#current_per_pin should be positive value
def get_power_with_balance( volt_psu, current_per_pin, ohm_list):
    power_total = 0
    for ohm in ohm_list:

        volt_diff = (ohm * current_per_pin)
        v_vrm_in = volt_psu - volt_diff
        power = v_vrm_in * current_per_pin
        power_total += power
    
    return power_total

def get_current_at_max_power_with_balance( volt_psu, ohm_list, start, stop, iterations=2**10):
    #return recurse_current_at_max_power_with_balance( volt_psu, ohm_list, iteration=iterations, start=FL_ALM_ZERO, stop=FL_ALM_INF)
    
    x0 = start
    
    x4 = stop
    
    for i in range(iterations):
    
        x2 = (x0/2) + (x4/2)
        x1 = (x0/2) + (x2/2)
        x3 = (x2/2) + (x4/2)
        
        y0 = get_power_with_balance( volt_psu, x0, ohm_list)
        y1 = get_power_with_balance( volt_psu, x1, ohm_list)
        y2 = get_power_with_balance( volt_psu, x2, ohm_list)
        y3 = get_power_with_balance( volt_psu, x3, ohm_list)
        y4 = get_power_with_balance( volt_psu, x4, ohm_list)
        
        dy_0 = (y1-y0)
        dy_1 = (y2-y1)
        dy_2 = (y3-y2)
        dy_3 = (y4-y3)
        
        if dy_0 < 0:
            x4 = x2
        elif dy_1 < 0:
            x4 = x2
        elif dy_2 < 0:
            x0 = x1
            x4 = x3
        elif dy_3 < 0:
            x0 = x2
            x4 = x4
        else:
            x0 = x2
            x4 = x4
    return x0

def get_current_at_power_with_balance( volt_psu, ohm_list, start, stop, power_target, iterations=2**10):
    #return recurse_current_at_max_power_with_balance( volt_psu, ohm_list, iteration=iterations, start=FL_ALM_ZERO, stop=FL_ALM_INF)
    
    x0 = start
    x2 = stop
    
    for i in range(iterations):
    
        x1 = (x0/2) + (x2/2)
        
        y0 = get_power_with_balance( volt_psu, x0, ohm_list)
        y1 = get_power_with_balance( volt_psu, x1, ohm_list)
        y2 = get_power_with_balance( volt_psu, x2, ohm_list)
        
        if y1 < power_target:
            x0=x1
            x2=x2
        else:
            x0 = x0
            x2 = x1
    return x0

#common 12v net, no per-pin balancing
def values_no_balance( power_vrm, volt_psu, ohm_list_pins):
    recip_ohm_total = 0

    for ohm in ohm_list_pins:
        recip_ohm_total += 1/ohm
    
    v_vrm_in = quadratic_equation_larger( recip_ohm_total, -volt_psu*recip_ohm_total , power_vrm)
        
    pin_powers = []
    pin_currents = []
    pin_volts = []
    vrm_powers = []

    for ohm in ohm_list_pins:
        pin_volt = v_vrm_in #doesn't change per pin when common 12v net
        pin_volt_diff = volt_psu - v_vrm_in
        pin_current = pin_volt_diff/ohm
        pin_power = pin_volt_diff*pin_current
        pin_volts.append( pin_volt )
        pin_currents.append( pin_current )
        pin_powers.append( pin_power )
        vrm_powers.append( power_vrm / len(ohm_list_pins) )
    
    values = {
        "ohm_list_pins" : ohm_list_pins,
        "current_list_pins" : pin_currents,
        "volt_list_pins" : pin_volts,
        "power_list_pins" : pin_powers,
        "power_list_vrms" : vrm_powers
    }
    return values

def values_with_balance( power_vrm, volt_psu, ohm_list_pins):
    #first get current limits
    current_list_max = []
    for ohm in ohm_list_pins:
        current_list_max.append( volt_psu/ohm)
    
    current_max = max( current_list_max)
    
    #find peak power
    current_peak_pwr = get_current_at_max_power_with_balance( volt_psu, ohm_list_pins, 0, current_max, iterations=2**10)
    #print(current_peak_pwr)
    
    #find current at target power
    current_target_pwr = get_current_at_power_with_balance( volt_psu, ohm_list_pins, 0, current_peak_pwr, power_vrm, iterations=2**10)
    #print(current_target_pwr)
    
    #volts at each pin
    pin_volts = []
    pin_powers = []
    pin_currents = []
    vrm_powers = []
    for ohm in ohm_list_pins:
        volt_diff= (ohm*current_target_pwr)
        
        volt = volt_psu - volt_diff
        power = volt_diff*current_target_pwr
        pin_volts.append(volt)
        pin_powers.append(power)
        pin_currents.append( current_target_pwr)
        vrm_powers.append( pin_volts[-1]*pin_currents[-1] )
    
    values = {
        "ohm_list_pins" : ohm_list_pins,
        "current_list_pins" : pin_currents,
        "volt_list_pins" : pin_volts,
        "power_list_pins" : pin_powers,
        "power_list_vrms" : vrm_powers
    }
    return values

def values_with_vrm_balance(power_vrm, volt_psu, ohm_list_pins):
    single_vrm_power = power_vrm / len(ohm_list_pins)
    
    pin_currents = []
    pin_volts = []
    pin_powers = []
    vrm_powers = []
    for ohm in ohm_list_pins:
        pin_currents.append( quadratic_equation_larger( -ohm, volt_psu, -single_vrm_power))
        pin_volts.append( volt_psu - pin_currents[-1]*ohm)
        pin_powers.append( pin_currents[-1]*(volt_psu-pin_volts[-1]))
        vrm_powers.append( pin_volts[-1]*pin_currents[-1] )
    
    values = {
        "ohm_list_pins" : ohm_list_pins,
        "current_list_pins" : pin_currents,
        "volt_list_pins" : pin_volts,
        "power_list_pins" : pin_powers,
        "power_list_vrms" : vrm_powers
    }
    return values


def dec_to_csv_str( a):
    #csv_num_dec = 3 #decimal points for calculatged values put in csv file
    return f"{a:.3f}"

import csv

def save_results_csv(filename, v_psu, p_vrm_total, regular_values, passive_bal_values ):

    init_parameters = [
            ["volt_psu", v_psu],
            ["power_vrm_total", p_vrm_total],
    ]

    header = [
        [ "Note"             , ""       , ""     , "" ] ,
        [ "Regular"          , "r_wire" , "ohms" , "" ] ,
        [ ""                 , "r_pin"  , "ohms" , "" ] ,
        [ ""                 , "i_path" , "amps" , "" ] ,
        [ ""                 , "p_wire" , "watts", "" ] ,
        [ ""                 , "p_pin"  , "watts", "" ] ,
        [ ""                 , "p_wire" , "watts", "total" ] ,
        [ ""                 , "p_pin"  , "watts", "total" ] ,
        [ ""                 , ""       , ""     , "" ] ,
        [ "Passive Balance"  , "r_wire" , "ohms" , "" ] ,
        [ ""                 , "r_pin"  , "ohms" , "" ] ,
        [ ""                 , "i_path" , "amps" , "" ] ,
        [ ""                 , "p_wire" , "watts", "" ] ,
        [ ""                 , "p_pin"  , "watts", "" ] ,
        [ ""                 , "p_wire" , "watts", "total" ] ,
        [ ""                 , "p_pin"  , "watts", "total" ] ,
        [ ""                 , ""       , ""     , "" ] ,
    ]
    
    #swap rows and columns, transpose
    header_t = list(map(list,zip(*header)))
    
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)

        writer.writerow(init_parameters[0])
        writer.writerow(init_parameters[1])
        writer.writerow("")
        writer.writerow(header_t[0])
        writer.writerow(header_t[1])
        writer.writerow(header_t[2])
        writer.writerow(header_t[3])
        
        num_configs = max(len(regular_values),
        len(passive_bal_values))
        
        for cfg_idx in range(num_configs):
        
            reg = regular_values[cfg_idx] if cfg_idx < len(regular_values) else None
            pas = passive_bal_values[cfg_idx] if cfg_idx < len(passive_bal_values) else None
            
            reg_len = len(reg["r_wire"]) if reg else 0
            pas_len = len(pas["r_wire"]) if pas else 0
            
            num_rows = max(reg_len, pas_len)

            have_written_reg_totals = False
            have_written_pas_totals = False
            total_reg_p_wire = sum( reg["p_wire"] )
            total_reg_p_pin  = sum( reg["p_pin"] )
            total_pas_p_wire = sum( pas["p_wire"] )
            total_pas_p_pin  = sum( pas["p_pin"] )
            
            for row_idx in range(num_rows):
            
                row = []
                
                #
                # regular columns
                #
                if reg and row_idx < reg_len:
                
                    row.extend([
                        "",
                        reg["r_wire"][row_idx],
                        reg["r_pin"][row_idx],
                        dec_to_csv_str( reg["i_path"][row_idx]),
                        dec_to_csv_str( reg["p_wire"][row_idx]),
                        dec_to_csv_str( reg["p_pin"][row_idx] ),
                    ])

                    if not have_written_reg_totals:
                        have_written_reg_totals = True
                        row.extend([
                            dec_to_csv_str( total_reg_p_wire),
                            dec_to_csv_str( total_reg_p_pin),
                        ])
                    else:
                        row.extend([
                            "",
                            "",
                        ])
                else:
                
                    row.extend([""] * 8)
                
                #
                # passive balance columns
                #
                if pas and row_idx < pas_len:
                    row.extend([
                        "",
                        pas["r_wire"][row_idx],
                        pas["r_pin"][row_idx],
                        dec_to_csv_str( pas["i_path"][row_idx]),
                        dec_to_csv_str( pas["p_wire"][row_idx]),
                        dec_to_csv_str( pas["p_pin"][row_idx] ),
                    ])

                    if not have_written_pas_totals:
                        have_written_pas_totals = True
                        row.extend([
                            dec_to_csv_str( total_pas_p_wire),
                            dec_to_csv_str( total_pas_p_pin),
                        ])
                    else:
                        row.extend([
                            "",
                            "",
                        ])
                else:
                    row.extend([""] * 8)
                
                #
                # Spacer column
                #
                row.append("")
                
                writer.writerow(row)
                
            # blank row between configurations
            writer.writerow([])
    
    ## Example usage
    #save_results_csv(
    # "results.csv",
    # balanced_values,
    # nonbalanced_values
    #)

def get_wire_pin_p( r_wire_arr, r_pin_arr, i_arr):
    p_wire_arr = [ i**2*r for i,r in zip( i_arr, r_wire_arr)]
    p_pin_arr = [ i**2*r for i,r in zip( i_arr, r_pin_arr)]

    return (p_wire_arr, p_pin_arr)

def main():

    regular_values = []
    passive_balance_values = []

    regular_csv_values_arr =[]
    passive_bal_csv_values_arr = []

    for idx_test_case in range( len( r_path_matrix1)):
        #print( idx_test_case)
        regular_values.append(          values_no_balance( power_vrm, volt_psu, r_path_matrix1[idx_test_case] ) )
        passive_balance_values.append(  values_no_balance( power_vrm, volt_psu, r_path_matrix2[idx_test_case] ) )


        regular_r_wire =  r_path_comp_matrix1[idx_test_case]["r_wire"]
        regular_r_pin  =  r_path_comp_matrix1[idx_test_case]["r_pin"]
        regular_i_path = regular_values[idx_test_case]["current_list_pins"]
        passive_bal_r_wire =  r_path_comp_matrix2[idx_test_case]["r_wire"]
        passive_bal_r_pin   =  r_path_comp_matrix2[idx_test_case]["r_pin"]
        passive_bal_i_path = passive_balance_values[idx_test_case]["current_list_pins"]

        (regular_p_wire, regular_p_pin)         = get_wire_pin_p( regular_r_wire, regular_r_pin, regular_i_path)
        (passive_bal_p_wire, passive_bal_p_pin) = get_wire_pin_p( passive_bal_r_wire, passive_bal_r_pin, passive_bal_i_path)

        #santiy checks to make sure the program didn't fail to calculate values correctly
        #sanity check1: all voltage diffs across wire and pin resistances are roughly the same
        expctd_volt_tolerance = 1e-9

        #volt_diff = [ i*(r_w + r_p) for i,r_w,r_p in zip( regular_i_path, regular_r_wire, regular_r_pin)]
        volt_reg = [ volt_psu-( i*(r_w + r_p)) for i,r_w,r_p in zip( regular_i_path, regular_r_wire, regular_r_pin)]
        actual_volt_tolerance = max(volt_reg)-min(volt_reg)
        if (actual_volt_tolerance > expctd_volt_tolerance):
            raise RuntimeError("regular voltage sanity check failed")

        #volt_diff = [ i*(r_w + r_p) for i,r_w,r_p in zip( passive_bal_i_path, passive_bal_r_wire, passive_bal_r_pin)]
        volt_passive = [ volt_psu-( i*(r_w + r_p)) for i,r_w,r_p in zip( passive_bal_i_path, passive_bal_r_wire, passive_bal_r_pin)]
        actual_volt_tolerance = max(volt_passive)-min(volt_passive)
        if (actual_volt_tolerance > expctd_volt_tolerance):
            raise RuntimeError("passive balance voltage sanity check failed")

        #sanity check2: total power load downstream is roughly what we expect
        expctd_p_tol = 1e-6
        p_reg = sum(regular_i_path)*volt_reg[0]
        p_passive = sum(passive_bal_i_path)*volt_passive[0]
        actual_p_tol = abs( power_vrm - p_reg)
        if (actual_p_tol > expctd_p_tol):
            raise RuntimeError("regular power load sanity check failed")

        passive_p_tol = abs( power_vrm - p_passive)
        if (passive_p_tol > expctd_p_tol):
            raise RuntimeError("passive balance power load sanity check failed")



        regular_csv_values = {
            "r_wire": regular_r_wire,
            "r_pin":  regular_r_pin, 
            "i_path": regular_i_path,
            "p_wire": regular_p_wire,
            "p_pin":  regular_p_pin
        } 

        passive_bal_csv_values = {
            "r_wire": passive_bal_r_wire,
            "r_pin":  passive_bal_r_pin, 
            "i_path": passive_bal_i_path,
            "p_wire": passive_bal_p_wire,
            "p_pin":  passive_bal_p_pin
        }

        regular_csv_values_arr.append( regular_csv_values)
        passive_bal_csv_values_arr.append( passive_bal_csv_values) 
   
    
    save_results_csv("results.csv", volt_psu, power_vrm, regular_csv_values_arr, passive_bal_csv_values_arr)
    

main()
#plot_test()
