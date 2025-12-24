# Instance where the intervention is fixed. Here, ITN is implemented no matter what.
# It loops through the years of interest.

xml_interventions = root.find('.//interventions', ns)
xml_interventions.clear()

human_intervention = etree.Element('human')

# Add ITN as set intervention
xml_interventions.set('name', "ITN")
itn_define = etree.parse(f'{pth_templates}/{pth_itn_definition_file}').getroot()
human_intervention.append(itn_define)

for year in range(p_year_itn_deploy_begin, p_year_itn_deploy_end + 1):
    itn_coverage = site_data[args.site][str(year)]['itn_coverage']
    
    itn_deploy = etree.parse(f'{pth_templates}/{pth_itn_deployment_file}').getroot()
    itn_deploy_elements = itn_deploy.find('.//deploy')
    itn_deploy_elements.set('time', f"{year}-01-01")
    itn_deploy_elements.set('coverage', str(itn_coverage))
    human_intervention.append(itn_deploy)