#!/usr/bin/env python3

# This Python script is used to generate one input XML file for OpenMalaria,
# within a Nextflow pipeline. In other words, we are generating the one
# XML file for one scenario within this Python script.
#
# Supporting files:
# - om_parameters.json provides all user-defined OpenMalaria model parameters
# - parameter_options.txt provides options for the above model parameters
# 
# Script sections:
# - MODEL INPUTS are user-defined OpenMalaria model parameters
# - DATA INPUTS are model parameters defined by real-world data, e.g. 
#   treatment coverages and seasonality
# - MODIFY BASE XML modifies the XML template using the above inputs
# - WRITE TO OUTPUT writes the resulting XML file to output

from lxml import etree
import xml.etree.ElementTree as ET
import os
import json
import argparse
import tempfile
import atexit

# ==============================================================
# MODEL INPUTS
# ==============================================================

# Parse arguments
parser = argparse.ArgumentParser()
parser.add_argument('--params', required=True)
parser.add_argument('--site_data', required=True)
parser.add_argument('--site', required=True)
parser.add_argument('--intervention')
parser.add_argument('--nseeds', type=int, required=True)
parser.add_argument('--eir', type=int, required=True)
args = parser.parse_args()

p_site = args.site
p_nseeds = args.nseeds
p_intervention = args.intervention
p_eir = args.eir

# --------------------------------------------------------------
# Load lookup data
# --------------------------------------------------------------
with open(args.site_data, 'r') as f:
    site_data = json.load(f)

data = site_data[args.site][str(args.year)]

itn_coverage = data['itn_coverage']
seasonality = data['seasonality']  # List of 12 monthly values

# --------------------------------------------------------------
# Parse parameters from user-defined JSON
# --------------------------------------------------------------
with open(args.params, 'r') as f:
    params = json.load(f)

p_om_version = params['om_version']
p_model_outputs = params['model_outputs']
p_population_size = params['population_size']
p_age_groups = params['age_groups']
p_survey_diagnostic = params['survey_diagnostic']

# Intervention parameters
p_rtss_coverage_dose1 = params['rtss_coverage_dose1']
p_rtss_coverage_dose2 = params['rtss_coverage_dose2']
p_itn_coverage = params['itn_coverage']

# Time parameters
p_survey_monitoring_start = params['survey_monitoring_start']
p_survey_monitoring_end = params['survey_monitoring_end']
p_burn_in_year = params['year_start'] - params['burn_in_period_years'] - 5
p_timestep = params['timestep']

# Deployment
p_year_rtss_deploy_begin = params['year_rtss_deploy_begin']
p_year_rtss_deploy_end = params['year_rtss_deploy_end']
p_year_itn_deploy_begin = params['year_itn_deploy_begin']
p_year_itn_deploy_end = params['year_itn_deploy_end']

# Path to XML templates
pth_templates = params['pth_templates']
pth_base_xml = params['pth_base_xml']
pth_rtss_definition_file = params['pth_rtss_definition_file']
pth_rtss_deployment_file = params['pth_rtss_deployment_file']
pth_itn_definition_file = params['pth_itn_definition_file']
pth_itn_deployment_file = params['pth_itn_deployment_file']

# ==============================================================
# MODIFY BASE XML
# ==============================================================

# Modify XML with OM version, using tmp file
temp_xml = tempfile.NamedTemporaryFile(mode='w', suffix='.xml', delete=False)

with open(f'{pth_templates}/{pth_base_xml}', 'r') as f:
    content = f.read()

content = content.replace('@om_version@', str(p_om_version))

with temp_xml as f:
    f.write(content)

# Parse the file
parser = etree.XMLParser(remove_blank_text=True)
tree = etree.parse(temp_xml.name, parser)

# Clean up when done
atexit.register(lambda: os.unlink(temp_xml.name))

root = tree.getroot()
ns = {'om': 'http://openmalaria.org/schema/scenario_48'}

root.find('.//demography', ns).set('popSize', str(p_population_size))
root.find('.//model/computationParameters', ns).set('iseed', str(p_nseeds))
root.find('.//entomology', ns).set('scaledAnnualEIR', str(p_eir))

root.find('.//monitoring/surveys/surveyTime', ns).text = p_survey_monitoring_start
root.find('.//monitoring/surveys/surveyTime', ns).set('repeatStep', f"{p_timestep}")
root.find('.//monitoring/surveys/surveyTime', ns).set('repeatEnd', str(p_survey_monitoring_end))
root.find('.//monitoring', ns).set('startDate', f"{p_burn_in_year}-01-01")
root.find('.//monitoring/surveys', ns).set('diagnostic', str(p_survey_diagnostic))

# --------------------------------------------------------------
# Interventions
# --------------------------------------------------------------

xml_interventions = root.find('.//interventions', ns)
xml_interventions.clear()

human_intervention = etree.Element('human')

# Add modules/fixed-interventions.py or modules/vary-interventions.py

# --------------------------------------------------------------
# Survey options
# --------------------------------------------------------------
xml_survey_options = root.find('.//monitoring/SurveyOptions', ns)

if xml_survey_options is not None:
    xml_survey_options.clear()
    
    for model_output in p_model_outputs:
        option = etree.SubElement(xml_survey_options, 'option')
        option.set('name', model_output)
        
# --------------------------------------------------------------
# Update age groups
# --------------------------------------------------------------
xml_monitoring = root.find('.//monitoring', ns)
xml_age_group = xml_monitoring.find('.//ageGroup', ns)

if xml_age_group is not None:
    xml_age_group.clear()
    xml_age_group.set('lowerbound', '0')
    
    # Add new group elements with specified upperbounds
    for upperbound in p_age_groups:
        group = etree.SubElement(xml_age_group, 'group')
        group.set('upperbound', str(upperbound))

# --------------------------------------------------------------
# EIRs in seasonality (replace all with one EIR)
# --------------------------------------------------------------
for xml_anopheles in root.findall('.//entomology/vector/anopheles', ns):
    xml_monthlyValues = xml_anopheles.find('.//seasonality/monthlyValues', ns)
    xml_monthlyValues.clear()
    xml_monthlyValues.set('smoothing', 'fourier')
    
    for i in range(12):
        etree.SubElement(xml_monthlyValues, 'value').text = str(p_eir)

# ==============================================================
# WRITE TO OUTPUT
# ==============================================================

pth_out_filename = f"{p_intervention}_{p_eir:02d}_{p_nseeds:02d}.xml"
ET.indent(root, space="   ") # Make it clean!
tree.write(f"{pth_out_filename}", pretty_print=True, encoding='utf-8', xml_declaration=True)
