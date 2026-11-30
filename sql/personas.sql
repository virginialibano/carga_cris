with
  PersonasUD as 
          (select 
                    pce.prc_cod persona_id, 
                    pce.num_documento nif,
                    pce.email_deusto  email,
                    initcap(pce.nombre) nombre,
                    initcap(pce.apellido1) apellido1,
                    initcap(pce.apellido2) apellido2,
                    '' area_id,    
                    (case when codigo_categoria in (SELECT CATEGORIA_cod id
                                          FROM scg_cg.CG_CATEGORIA
                                         WHERE NVL (categoria_rect, categoria_rect_invest) IS NOT NULL) then codigo_categoria else null end)  categoria_id,
                                                             TO_CHAR (
                     (SELECT MIN (inicio_relacion)
                        FROM scg_cg.VM_CG_REL_DETECTADAS
                       WHERE     scg_cg.VM_CG_REL_DETECTADAS.prc_cod = pce.prc_cod
                             AND id_relacion LIKE 'CONT%'
                             AND NVL (id_modelo_mgpud, 0) <> 7),
                     'YYYY-MM-DD')                           fecha_inicio,
                 TO_CHAR (
                     (SELECT MAX (a.fin_relacion)
                        FROM scg_cg.vm_cg_rel_detectadas a
                       WHERE     a.id_tipo_relacion in (1, 2)
                             AND a.prc_cod = pce.prc_cod
                             AND a.prc_cod NOT IN
                                     (SELECT prc_cod
                                        FROM scg_cg.vm_cg_rel_detectadas r1
                                       WHERE     r1.prc_cod = pce.prc_cod
                                             AND r1.id_tipo_relacion in (1, 2)-- Relación laboral
                                             AND r1.id_estado_relacion = 6 -- Activo en el periodo de la relación
                                             AND TO_CHAR (r1.fin_rel_fixed, 'yyyymmdd') >
                                                 TO_CHAR (SYSDATE - 15, 'yyyymmdd')
                                             AND TO_CHAR (r1.inicio_rel_fixed,
                                                          'yyyymmdd') <=
                                                 TO_CHAR (SYSDATE, 'yyyymmdd')
                                             AND entidad_fiscal = pce.entidad_fiscal)),
                     'YYYY-MM-DD')                           fecha_fin,
                    decode (pce.sexo_cod, 1, 'hombre', 2, 'mujer') genero,
                    (
                        case 
                            when pce.id_estado_relacion in (3,4) then 'investigador_jubilado' -- 3=Jubilados, 4=Eméritos
                            when pce.id_estado_relacion = 6 and to_char(sysdate,'yyyymmdd') between to_char(pce.inicio_rel_fixed,'yyyymmdd') and to_char(pce.fin_rel_fixed,'yyyymmdd') then 'investigador_actual'
                            else 'ex_investigador'
                        end
                    ) rol,
                    to_char (pce.fecha_nacimiento, 'YYYY-MM-DD') fecha_nacimiento,
                    '' fecha_defuncion,
                    '' sir_eppn
                from scg_cg.vm_cg_personas_curso pce
                where 
                    substr(pce.aac_curso,1,4) = (select substr(cte.datosseleccion,1,4) from integra.tga168 cte where cte.codigoseleccion = 'SGI_ACADA_ACTIVO') -- Del curso en vigor
                    and nvl(pce.id_entidad_fiscal,1) = 1 -- 1=UD 
                    and (
                        ( -- Los PI y PDI los cogemos todos
                            pce.id_colectivo in (2,3,5,6) -- 2=PDI, 3=PI, 5=PDI-SJ, 6=PI-SJ
                            --and ded_cod<>1
                            and pce.id_estado_relacion in (1,2,3,4,5,6,7) -- 1=Exced. con retorno, 2=Exced. sin retorno, 3=Jubilados, 4=Eméritos, 5=Baja, 6=Activa 7=Futura contratación
                        )
                        or 
                        ( -- Los PAS solo cogemos los que pertenecen a un equipo de investigación y solo cogemos los que a día de hoy están activos                    
                            pce.id_colectivo in (1, 4) -- 1=PAS, 4=PAS-SJ
                            and pce.id_estado_relacion in (6,7) -- 6=Activa
                            and pce.prc_cod in( -- Pertenece a un equipo de investigación activo
                                select miembro_equipo.codigo_investigador
                                from cientia_dba.v_ex_equipo_miembros miembro_equipo
                                where nvl(miembro_equipo.fecha_fin_investigador,sysdate+1) > sysdate
                            )
                        )
						OR pce.prc_cod IN (2912,38321,935,744,39859,820,1885,24023)
                    )
                    and to_char(sysdate,'yyyymmdd') between to_char(pce.inicio_rel_fixed,'yyyymmdd') and to_char(pce.fin_rel_fixed,'yyyymmdd') -- En vigor en SYSDATE
                    and pce.id_entidad is not null -- que tenga registro de persona
                    ),
    personasFD as 
         (select 
                    pce.prc_cod persona_id, 
                    pce.num_documento nif,
                    pce.email_deusto  email,
                    initcap(pce.nombre) nombre,
                    initcap(pce.apellido1) apellido1,
                    initcap(pce.apellido2) apellido2,
                    '' area_id,    
                    (case when codigo_categoria in (SELECT CATEGORIA_cod id
                                          FROM scg_cg.CG_CATEGORIA
                                         WHERE NVL (categoria_rect, categoria_rect_invest) IS NOT NULL) then codigo_categoria else null end)  categoria_id,
                     TO_CHAR (
                     (SELECT MIN (inicio_relacion)
                        FROM scg_cg.VM_CG_REL_DETECTADAS
                       WHERE     scg_cg.VM_CG_REL_DETECTADAS.prc_cod = pce.prc_cod
                             AND id_relacion LIKE 'CONT%'
                             AND NVL (id_modelo_mgpud, 0) <> 7),
                     'YYYY-MM-DD')                           fecha_inicio,
                 TO_CHAR (
                     (SELECT MAX (a.fin_relacion)
                        FROM scg_cg.vm_cg_rel_detectadas a
                       WHERE     a.id_tipo_relacion in (1, 2)
                             AND a.prc_cod = pce.prc_cod
                             AND a.prc_cod NOT IN
                                     (SELECT prc_cod
                                        FROM scg_cg.vm_cg_rel_detectadas r1
                                       WHERE     r1.prc_cod = pce.prc_cod
                                             AND r1.id_tipo_relacion in (1, 2) -- Relación laboral
                                             AND r1.id_estado_relacion = 6 -- Activo en el periodo de la relación
                                             AND TO_CHAR (r1.fin_rel_fixed, 'yyyymmdd') >
                                                 TO_CHAR (SYSDATE - 15, 'yyyymmdd')
                                             AND TO_CHAR (r1.inicio_rel_fixed,
                                                          'yyyymmdd') <=
                                                 TO_CHAR (SYSDATE, 'yyyymmdd')
                                             AND entidad_fiscal = pce.entidad_fiscal)),
                     'YYYY-MM-DD')                           fecha_fin,
                    decode (pce.sexo_cod, 1, 'hombre', 2, 'mujer') genero,
                    (
                        case 
                            when pce.id_estado_relacion in (3,4) then 'investigador_jubilado' -- 3=Jubilados, 4=Eméritos
                            when pce.id_estado_relacion = 6 and to_char(sysdate,'yyyymmdd') between to_char(pce.inicio_rel_fixed,'yyyymmdd') and to_char(pce.fin_rel_fixed,'yyyymmdd') then 'investigador_actual'
                            else 'ex_investigador'
                        end
                    ) rol,
                    to_char (pce.fecha_nacimiento, 'YYYY-MM-DD') fecha_nacimiento,
                    '' fecha_defuncion,
                    '' sir_eppn
                from scg_cg.vm_cg_personas_curso pce
                where --pce.prc_cod=8581 and
                    substr(pce.aac_curso,1,4) = (select substr(cte.datosseleccion,1,4) from integra.tga168 cte where cte.codigoseleccion = 'SGI_ACADA_ACTIVO') -- Del curso en vigor
                    and ( (nvl(pce.id_entidad_fiscal,1) = 2 and  ue_primaria_cod=299 )) --Orkestra
                    and (
                        ( -- Los PI y PDI los cogemos todos
                            pce.id_colectivo in (2,3,5,6) -- 2=PDI, 3=PI, 5=PDI-SJ, 6=PI-SJ
                            --and ded_cod<>1
                            and pce.id_estado_relacion in (1,2,3,4,5,6,7) -- 1=Exced. con retorno, 2=Exced. sin retorno, 3=Jubilados, 4=Eméritos, 5=Baja, 6=Activa 7=Futura contratación
                        )
                        or 
                        ( -- Los PAS solo cogemos los que pertenecen a un equipo de investigación y solo cogemos los que a día de hoy están activos                    
                            pce.id_colectivo in (1, 4) -- 1=PAS, 4=PAS-SJ
                            and pce.id_estado_relacion in (6,7) -- 6=Activa
                           /* and pce.prc_cod in( -- Pertenece a un equipo de investigación activo
                                select miembro_equipo.codigo_investigador
                                from cientia_dba.v_ex_equipo_miembros miembro_equipo
                                where nvl(miembro_equipo.fecha_fin_investigador,sysdate+1) > sysdate
                            )*/
                        )
                    )
                    and to_char(sysdate,'yyyymmdd') between to_char(pce.inicio_rel_fixed,'yyyymmdd') and to_char(pce.fin_rel_fixed,'yyyymmdd') -- En vigor en SYSDATE
                    and pce.id_entidad is not null -- que tenga registro de persona
                    ),
    PersonasVisitantes as 
          (select 
                    pce.prc_cod persona_id, 
                    pce.num_documento nif,
                    pce.email_deusto  email,
                    initcap(pce.nombre) nombre,
                    initcap(pce.apellido1) apellido1,
                    initcap(pce.apellido2) apellido2,
                    '' area_id,    
                   null categoria_id,
                                                            null                       fecha_inicio,
                null                     fecha_fin,
                    decode (pce.sexo_cod, 1, 'hombre', 2, 'mujer') genero,
                    'ex_investigador'  rol,
                    to_char (pce.fecha_nacimiento, 'YYYY-MM-DD') fecha_nacimiento,
                    '' fecha_defuncion,
                    '' sir_eppn
                from scg_cg.vm_cg_personas_curso pce
                where 
                    substr(pce.aac_curso,1,4) = (select substr(cte.datosseleccion,1,4) from integra.tga168 cte where cte.codigoseleccion = 'SGI_ACADA_ACTIVO') -- Del curso en vigor
                    --and (id_colectivo in (11, 9 ) or id_colectivo is null )--visitante
                    and prc_cod in (select prc_cod from scg_cg.vm_cg_rel_detectadas 
                    where id_colectivo in (2,3,5,6) --2=PDI, 3=PI, 5=PDI-SJ, 6=PI-SJ
                        ) -- son visitantes pero han sido PDI o PI
                    and to_char(sysdate,'yyyymmdd') between to_char(pce.inicio_rel_fixed,'yyyymmdd') and to_char(pce.fin_rel_fixed,'yyyymmdd') -- En vigor en SYSDATE
                    and pce.id_entidad is not null -- que tenga registro de persona
                    )
                    select * from PersonasUD where persona_id not in (select persona_id from personasFD where fecha_fin is null)
                      union
                      select * from personasFD  where persona_id not in (select persona_id from personasUD where persona_id not in (select persona_id from personasFD where fecha_fin is null)) 
                      union
                      select * from PersonasVisitantes where persona_id not in (select persona_id from personasFD  )
                        and persona_id not in (select persona_id from PersonasUD) 
            
        