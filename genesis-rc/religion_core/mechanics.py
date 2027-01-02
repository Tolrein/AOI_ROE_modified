"""Religion state, drift, reform and shared institutions. Returns {path: text}. Numbers are gameplay proposals."""
SHARES=['el','yahweh','mixed','local']
PRACTICES=['baal','asherah','heights','home']
CATEGORIES=['war','economy','culture','fertility']
# Deity placed in a slot whose current cult is not allowed in the new stage.
SUCCESSOR={2:dict(war='ny_rel_gibbor',economy='ny_rel_jire',culture='ny_rel_szofet',fertility='ny_rel_roi'),
           3:dict(war='ny_rel_cewaot',economy='ny_rel_jire',culture='ny_rel_szofet',fertility='ny_rel_roi'),
           4:dict(war='ny_hosts',economy='ny_flocks',culture='ny_covenant',fertility='ny_fields')}
SHARE_SHIFT={2:.45,3:.5,4:.5}      # part of each non-Yahweh share that stays after the reform
PRACTICE_SHIFT={2:(.7,.9,.9,1),3:(.3,.5,.6,.9),4:(.2,.3,.2,.7)}
CAPS={1:(60,40),2:(80,70),3:(95,90),4:(100,100)}
REFORM_COST=50

def allowed(db,stage,category):
    groups={1:('YHWH','El','Canaan','Relic'),2:('YHWH','El','Relic'),3:('YHWH',)}
    if stage==4:return [SUCCESSOR[4][category]]
    return ['ny_rel_'+k for k,r in db.items() if r['category']==category and r['group'] in groups[stage]
            and (stage>1 or r['group']!='YHWH' or r.get('early'))]

def seed(name,p):
    s=f'ny_rel_seed_{name} = {{\n'
    def put(var,value):return f'    set_variable = {{ name = ny_rel_{var} value = {value} }}\n'
    s+=put('fidelity',p['fidelity'])+put('cult_centralization',p['centralization'])
    s+=''.join(put('share_'+k,p['shares'][k]) for k in SHARES)+''.join(put('practice_'+k,p['practices'][k]) for k in PRACTICES)
    if 'sanctuary' in p:s+=put('sanctuary','p:%d'%p['sanctuary'])
    return s+'}\n'

def effects(c):
    db,profiles=c['deities'],c['profiles']
    out=''.join(seed(t,p) for t,p in profiles.items())+seed('other',c['other'])
    pick=''
    for i,t in enumerate(profiles):pick+=f"        {'if' if not i else 'else_if'} = {{ limit = {{ tag = {t} }} ny_rel_seed_{t} = yes }}\n"
    out+='''ny_rel_init = {
    if = {
        limit = { ny_rel_tribe = yes NOT = { has_variable = ny_rel_stage } }
        set_variable = { name = ny_rel_stage value = 1 }
    }
    if = {
        limit = { ny_rel_tribe = yes NOT = { has_variable = ny_rel_fidelity } }
'''+pick+'''        else = { ny_rel_seed_other = yes }
        ny_rel_refresh = yes
    }
}
ny_rel_refresh = {
    ny_rel_refresh_priest = yes
    ny_rel_refresh_sites = yes
    ny_rel_refresh_progress = yes
}
ny_rel_refresh_priest = {
    if = {
        limit = { NOT = { office_is_empty = office_high_priest } }
        job_holder:office_high_priest = { save_scope_as = ny_rel_priest }
        set_variable = { name = ny_rel_high_priest value = scope:ny_rel_priest }
    }
    else_if = {
        limit = { NOT = { office_is_empty = office_high_priest_monarchy } }
        job_holder:office_high_priest_monarchy = { save_scope_as = ny_rel_priest }
        set_variable = { name = ny_rel_high_priest value = scope:ny_rel_priest }
    }
    else_if = {
        limit = { has_variable = ny_rel_high_priest }
        remove_variable = ny_rel_high_priest
    }
}
'''
    cities=c['levite_cities']
    out+='''ny_rel_refresh_sites = {
    if = {
        limit = { has_variable = ny_rel_sanctuary }
        save_scope_as = ny_rel_country
        if = {
            limit = { var:ny_rel_sanctuary = { has_owner = yes owner = scope:ny_rel_country } }
            set_variable = { name = ny_rel_sanctuary_status value = 1 }
        }
        else = { set_variable = { name = ny_rel_sanctuary_status value = 2 } }
    }
    if = {
        limit = { NOT = { has_global_variable = ny_rel_ark_site } }
        set_global_variable = { name = ny_rel_ark_site value = p:%d }
    }
    set_variable = { name = ny_rel_ark value = global_var:ny_rel_ark_site }
    set_variable = { name = ny_rel_ark_status value = 2 }
    set_variable = { name = ny_rel_levites value = 10 }
    if = {
        limit = { global_var:ny_rel_ark_site = { has_owner = yes owner = { ny_rel_tribe = yes } } }
        set_variable = { name = ny_rel_ark_status value = 1 }
        change_variable = { name = ny_rel_levites add = 15 }
    }
    set_variable = { name = ny_rel_levite_cities value = 0 }
'''%c['ark']['site']
    for p in cities:
        out+=f'''    if = {{
        limit = {{ p:{p} = {{ has_owner = yes owner = {{ ny_rel_tribe = yes }} }} }}
        change_variable = {{ name = ny_rel_levites add = 5 }}
        if = {{ limit = {{ owns = {p} }} change_variable = {{ name = ny_rel_levite_cities add = 1 }} }}
    }}
'''
    out+='''    set_global_variable = { name = ny_rel_levites_standing value = var:ny_rel_levites }
}
ny_rel_refresh_progress = {
    if = {
        limit = { ny_rel_stage_4 = yes }
        if = { limit = { has_variable = ny_rel_stage_progress } remove_variable = ny_rel_stage_progress }
    }
    else = { set_variable = { name = ny_rel_stage_progress value = ny_rel_stage_progress_value } }
}
ny_rel_tick = {
    ny_rel_init = yes
    if = {
        limit = { ny_rel_tribe = yes }
        ny_rel_refresh_priest = yes
        ny_rel_refresh_sites = yes
        ny_rel_drift = yes
        ny_rel_reform_tick = yes
        ny_rel_refresh_progress = yes
    }
}
'''
    def add(var,v):return f'change_variable = {{ name = ny_rel_{var} add = {v} }}'
    def move(a,b,v,floor):return f'    if = {{ limit = {{ {{COND}} var:ny_rel_share_{a} >= {floor} }} {add("share_"+a,-v)} {add("share_"+b,v)} }}\n'
    d='ny_rel_drift = {\n    change_variable = { name = ny_rel_fidelity add = ny_rel_fidelity_change }\n    change_variable = { name = ny_rel_cult_centralization add = ny_rel_centralization_change }\n'
    for i,var in enumerate(('fidelity','cult_centralization')):
        d+=f'    if = {{ limit = {{ var:ny_rel_{var} < 0 }} set_variable = {{ name = ny_rel_{var} value = 0 }} }}\n'
        for stage,cap in CAPS.items():
            d+=f'    if = {{ limit = {{ ny_rel_stage_{stage} = yes var:ny_rel_{var} > {cap[i]} }} set_variable = {{ name = ny_rel_{var} value = {cap[i]} }} }}\n'
    # Transfers keep the sum at exactly 100.
    for cond,args in [('var:ny_rel_fidelity >= 35',('local','mixed',.03,10)),('var:ny_rel_fidelity >= 35',('mixed','yahweh',.03,10)),
                      ('NOT = { ny_rel_stage_1 = yes }',('el','yahweh',.03,5)),
                      ('var:ny_rel_fidelity < 20',('yahweh','mixed',.01,2)),('var:ny_rel_fidelity < 20',('mixed','local',.01,5))]:
        d+=move(*args).replace('{COND}',cond)
    has=lambda *k:'OR = { '+' '.join('has_deity_in_pantheon = deity:omen_ny_rel_'+x for x in k)+' }'
    for name,gods in (('baal',('baal','hadad')),('asherah',('aszera',))):
        v='practice_'+name
        d+=f'''    if = {{ limit = {{ {has(*gods)} var:ny_rel_{v} < 90 }} {add(v,.03)} }}
    else_if = {{ limit = {{ var:ny_rel_{v} >= 5 }} {add(v,-.02)} }}
    if = {{ limit = {{ OR = {{ ny_rel_stage_3 = yes ny_rel_stage_4 = yes }} var:ny_rel_{v} >= 1 }} {add(v,-.05)} }}
'''
    d+=f'''    if = {{ limit = {{ var:ny_rel_cult_centralization >= 40 var:ny_rel_practice_heights >= 5 }} {add('practice_heights',-.03)} }}
    else_if = {{ limit = {{ var:ny_rel_cult_centralization < 40 var:ny_rel_practice_heights < 85 }} {add('practice_heights',.01)} }}
    if = {{ limit = {{ OR = {{ ny_rel_stage_3 = yes ny_rel_stage_4 = yes }} var:ny_rel_practice_home >= 15 }} {add('practice_home',-.02)} }}
}}
'''
    out+=d+f'''ny_rel_renew_start = {{
    add_political_influence = -{REFORM_COST}
    set_variable = {{ name = ny_rel_reform_id value = 1 }}
    set_variable = {{ name = ny_rel_reform_progress value = 0 }}
}}
ny_rel_reform_tick = {{
    if = {{
        limit = {{ has_variable = ny_rel_reform_id NOT = {{ has_variable = ny_rel_reform_wait }} }}
        if = {{
            limit = {{ has_variable = ny_rel_high_priest }}
            change_variable = {{ name = ny_rel_reform_progress add = 2 }}
        }}
        if = {{
            limit = {{ var:ny_rel_reform_progress >= 100 }}
            set_variable = {{ name = ny_rel_reform_progress value = 100 }}
            set_variable = {{ name = ny_rel_reform_wait value = 1 }}
            if = {{ limit = {{ ny_rel_stage_1 = yes }} trigger_event = {{ id = ny_rel.2 }} }}
            else_if = {{ limit = {{ ny_rel_stage_2 = yes }} trigger_event = {{ id = ny_rel.3 }} }}
            else_if = {{ limit = {{ ny_rel_stage_3 = yes }} trigger_event = {{ id = ny_rel.4 }} }}
        }}
    }}
}}
ny_rel_reform_clear = {{
'''+''.join(f'    if = {{ limit = {{ has_variable = ny_rel_{v} }} remove_variable = ny_rel_{v} }}\n' for v in ('reform_id','reform_progress','reform_wait'))+'''}
ny_rel_reform_delay = {
    if = { limit = { has_variable = ny_rel_reform_wait } remove_variable = ny_rel_reform_wait }
    set_variable = { name = ny_rel_reform_progress value = 50 }
}
ny_rel_advance = {
    if = { limit = { ny_rel_stage_1 = yes } ny_rel_enter_2 = yes }
    else_if = { limit = { ny_rel_stage_2 = yes } ny_rel_enter_3 = yes }
    else_if = { limit = { ny_rel_stage_3 = yes } ny_rel_enter_4 = yes }
}
'''
    for stage in (2,3,4):
        out+=f'ny_rel_enter_{stage} = {{\n    set_variable = {{ name = ny_rel_stage value = {stage} }}\n    ny_rel_reform_clear = yes\n'
        for cat in CATEGORIES:
            keep=' '.join(f'has_deity_in_pantheon = deity:omen_{k}' for k in allowed(db,stage,cat))
            out+=f'    if = {{ limit = {{ NOT = {{ OR = {{ {keep} }} }} }} add_deity_to_pantheon = {{ deity = deity:omen_{SUCCESSOR[stage][cat]} }} }}\n'
        keep=SHARE_SHIFT[stage]
        for k in ('el','mixed','local'):out+=f'    change_variable = {{ name = ny_rel_share_{k} multiply = {keep} }}\n'
        out+='    set_variable = { name = ny_rel_share_yahweh value = 100 }\n'+''.join(f'    change_variable = {{ name = ny_rel_share_yahweh subtract = var:ny_rel_share_{k} }}\n' for k in ('el','mixed','local'))
        for k,m in zip(PRACTICES,PRACTICE_SHIFT[stage]):
            if m!=1:out+=f'    change_variable = {{ name = ny_rel_practice_{k} multiply = {m} }}\n'
        out+='    add_stability = -5\n    ny_rel_refresh_progress = yes\n}\n'
    return out

def values(c):
    db=c['deities']
    count=lambda groups,v:''.join(f'    if = {{ limit = {{ has_deity_in_pantheon = deity:omen_ny_rel_{k} }} add = {v} }}\n' for k,r in db.items() if r['group'] in groups)
    s='''ny_rel_fidelity_change = {
    value = -0.02
    if = { limit = { has_variable = ny_rel_high_priest } add = 0.02 }
    if = { limit = { has_variable = ny_rel_sanctuary_status var:ny_rel_sanctuary_status = 1 } add = 0.02 }
    if = { limit = { has_variable = ny_rel_ark_status var:ny_rel_ark_status = 1 } add = 0.01 }
    if = { limit = { has_variable = ny_rel_levite_cities var:ny_rel_levite_cities >= 1 } add = 0.01 }
    if = { limit = { NOT = { ny_rel_stage_1 = yes } } add = 0.01 }
'''+count(('YHWH',),.01)+count(('Canaan',),-.01)+'''}
ny_rel_centralization_change = {
    value = -0.01
    if = { limit = { has_variable = ny_rel_sanctuary_status var:ny_rel_sanctuary_status = 1 } add = 0.02 }
    if = { limit = { owns = %d has_variable = ny_rel_ark_status } add = 0.01 }
    if = { limit = { var:ny_rel_fidelity >= 40 } add = 0.01 }
    if = { limit = { var:ny_rel_fidelity >= 60 } add = 0.02 }
    if = { limit = { var:ny_rel_practice_heights >= 60 } add = -0.01 }
    if = { limit = { ny_rel_stage_3 = yes } add = 0.03 }
}
'''%c['ark']['site']
    for kind in ('fidelity','centralization'):
        s+=f'ny_rel_req_{kind} = {{\n    value = 100\n'+''.join(f'    if = {{ limit = {{ ny_rel_stage_{int(k)-1} = yes }} value = {r[kind]} }}\n' for k,r in c['reform'].items())+'}\n'
    s+='''ny_rel_ready_fidelity = {
    value = var:ny_rel_fidelity
    multiply = 100
    divide = ny_rel_req_fidelity
}
ny_rel_ready_centralization = {
    value = var:ny_rel_cult_centralization
    multiply = 100
    divide = ny_rel_req_centralization
}
ny_rel_stage_progress_value = {
    value = ny_rel_ready_fidelity
    if = { limit = { ny_rel_ready_centralization < ny_rel_ready_fidelity } value = ny_rel_ready_centralization }
    min = 0
    max = 100
}
'''
    return s

def triggers(c):
    tags=' '.join('tag = '+t for t in c['profiles'])
    ai=' '.join(f'AND = {{ ny_rel_stage_{int(k)-1} = yes current_date >= {r["ai_from"]}.1.1 }}' for k,r in c['reform'].items())
    return f'''ny_rel_tribe = {{ religion = ny_yahweh }}
ny_rel_other = {{ NOT = {{ OR = {{ {tags} }} }} }}
ny_rel_can_see_renewal = {{
    ny_rel_tribe = yes
    has_variable = ny_rel_fidelity
    ny_rel_stage_4 = no
    NOT = {{ has_variable = ny_rel_reform_id }}
}}
ny_rel_can_renew = {{
    custom_tooltip = {{ text = ny_rel_need_fidelity var:ny_rel_fidelity >= ny_rel_req_fidelity }}
    custom_tooltip = {{ text = ny_rel_need_centralization var:ny_rel_cult_centralization >= ny_rel_req_centralization }}
    custom_tooltip = {{ text = ny_rel_need_priest has_variable = ny_rel_high_priest }}
    custom_tooltip = {{ text = ny_rel_need_sanctuary OR = {{ NOT = {{ has_variable = ny_rel_sanctuary_status }} var:ny_rel_sanctuary_status = 1 }} }}
    political_influence >= {REFORM_COST}
    stability >= 40
    war = no
}}
ny_rel_ai_time = {{ OR = {{ is_ai = no {ai} }} }}
'''

def files(c):
    loc={
     'ny_rel_renew_covenant':'Renew the Covenant',
     'ny_rel_renew_covenant_desc':'Gather the elders at the sanctuary and renew the covenant with Yahweh. The reform takes about four years and needs a serving high priest. At its end the tribe may enter the next religious stage. Cults that the new stage does not allow leave the pantheon.',
     'ny_rel_need_fidelity':'Fidelity of at least [GuiScope.SetRoot(Player.MakeScope).ScriptValue(\'ny_rel_req_fidelity\')|0]',
     'ny_rel_need_centralization':'Cult centralization of at least [GuiScope.SetRoot(Player.MakeScope).ScriptValue(\'ny_rel_req_centralization\')|0]',
     'ny_rel_need_priest':'A high priest is in office','ny_rel_need_sanctuary':'We hold our main sanctuary',
     'ny_rel_t2':'Yahweh Alone Leads Us','ny_rel_d2':'The elders have renewed the covenant. Yahweh now stands above every other name in our shrines. The gods of Canaan lose their place in the pantheon, while the names of El are still spoken beside His.',
     'ny_rel_t3':'No Other Gods Before Him','ny_rel_d3':'The high places are to be torn down and the sacred poles cut. Where the bronze serpent was honoured, it will be broken, for the people have burned incense to it. (2 Kings 18:4)\\n\\nOnly the names of Yahweh will remain in the pantheon.',
     'ny_rel_t4':'The Book of the Covenant','ny_rel_d4':'The law is read aloud before all the people. Yahweh is no longer only our God, but the only God. Our faith no longer depends on a throne or a border.',
     'ny_rel_accept':'We will do, and we will obey','ny_rel_delay':'The people are not ready',
    }
    events='namespace = ny_rel\n'
    for n,pic in ((2,'ny_council'),(3,'ny_idol'),(4,'ny_levite_priest')):
        events+=f'''ny_rel.{n} = {{
    type = country_event
    title = ny_rel_t{n}
    desc = ny_rel_d{n}
    picture = {pic}
    trigger = {{ ny_rel_tribe = yes ny_rel_stage_{n-1} = yes has_variable = ny_rel_reform_id }}
    option = {{
        name = ny_rel_accept
        ai_chance = {{ factor = 90 }}
        ny_rel_advance = yes
    }}
    option = {{
        name = ny_rel_delay
        ai_chance = {{ factor = 10 }}
        ny_rel_reform_delay = yes
    }}
}}
'''
    return {
     'common/scripted_effects/ny_rel_core.txt':effects(c),
     'common/script_values/ny_rel_core.txt':values(c),
     'common/scripted_guis/ny_rel_core.txt':'''ny_rel_renew_covenant_sgui = {
    scope = country
    is_shown = { ny_rel_can_see_renewal = yes }
    is_valid = { ny_rel_can_renew = yes }
    ai_is_valid = { always = no }
    effect = { if = { limit = { ny_rel_can_see_renewal = yes } ny_rel_renew_start = yes } }
}
''',
     'decisions/ny_rel_core.txt':'''country_decisions = {
    ny_rel_renew_covenant = {
        potential = { ny_rel_can_see_renewal = yes ny_rel_ai_time = yes }
        allow = { ny_rel_can_renew = yes }
        effect = { ny_rel_renew_start = yes }
        ai_will_do = { base = 1 }
    }
}
''',
     'events/ny_rel_core.txt':events},triggers(c),loc
