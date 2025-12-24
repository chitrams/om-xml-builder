# Interventions vary, i.e. there is a decision tree for which interventions will
# be implemented. In this case, the options are:
#    1. Control
#    2. ITNs only
#    3. RTS,S only
#    4. Both ITNs and RTS,S

xml_interventions = root.find('.//interventions', ns)
xml_interventions.clear()

human_intervention = etree.Element('human')

if p_intervention == 'control':
    xml_interventions.set('name', "Control")
else:
    human_intervention = etree.Element('human')
    
    if p_intervention == 'rtss':
        xml_interventions.set('name', "RTS,S")
        rtss_define = etree.parse(f'{pth_templates}/{pth_rtss_definition_file}').getroot()
        human_intervention.append(rtss_define)
        
        rtss_deploy = etree.parse(f'{pth_templates}/{pth_rtss_deployment_file}').getroot()
        rtss_deploy_elements = rtss_deploy.findall('.//deploy')
        for deploy in rtss_deploy_elements:
            deploy.set('begin', f"{p_year_rtss_deploy_begin}-01-01")
            deploy.set('end', f"{p_year_rtss_deploy_end}-01-01")
        rtss_deploy_elements[0].set('coverage', str(p_rtss_coverage_dose1))
        rtss_deploy_elements[1].set('coverage', str(p_rtss_coverage_dose2))
        human_intervention.append(rtss_deploy)
        
    elif p_intervention == 'itn':
        xml_interventions.set('name', "ITN")
        itn_define = etree.parse(f'{pth_templates}/{pth_itn_definition_file}').getroot()
        human_intervention.append(itn_define)
        
        itn_deploy = etree.parse(f'{pth_templates}/{pth_itn_deployment_file}').getroot()
        itn_deploy_elements = itn_deploy.find('.//deploy')
        itn_deploy_elements.set('time', f"{p_year_itn_deploy_begin}-01-01")
        itn_deploy_elements.set('coverage', str(p_itn_coverage))
        human_intervention.append(itn_deploy)
    
    elif p_intervention == 'both':
        xml_interventions.set('name', "Both RTS,S and ITN")
        
        rtss_define = etree.parse(f'{pth_templates}/{pth_rtss_definition_file}').getroot()
        human_intervention.append(rtss_define)
        itn_define = etree.parse(f'{pth_templates}/itn_definition_snippet.xml').getroot()
        human_intervention.append(itn_define)
        
        rtss_deploy = etree.parse(f'{pth_templates}/{pth_rtss_deployment_file}').getroot()
        rtss_deploy_elements = rtss_deploy.findall('.//deploy')
        for deploy in rtss_deploy_elements:
            deploy.set('begin', f"{p_year_rtss_deploy_begin}-01-01")
            deploy.set('end', f"{p_year_rtss_deploy_end}-01-01")
        rtss_deploy_elements[0].set('coverage', str(p_rtss_coverage_dose1))
        rtss_deploy_elements[1].set('coverage', str(p_rtss_coverage_dose2))
        human_intervention.append(rtss_deploy)
        
        itn_deploy = etree.parse(f'{pth_templates}/{pth_itn_deployment_file}').getroot()
        itn_deploy_elements = itn_deploy.find('.//deploy')
        itn_deploy_elements.set('time', f"{p_year_itn_deploy_begin}-01-01")
        itn_deploy_elements.set('coverage', str(p_itn_coverage))
        human_intervention.append(itn_deploy)
    
    xml_interventions.append(human_intervention)
    