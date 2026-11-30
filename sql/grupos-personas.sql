with personas as  (select 
                    pce.prc_cod persona_id
                 from scg_cg.vm_cg_personas_curso pce
                where 
                    substr(pce.aac_curso,1,4) = (select substr(cte.datosseleccion,1,4) from integra.tga168 cte where cte.codigoseleccion = 'SGI_ACADA_ACTIVO') -- Del curso en vigor
                    and nvl(pce.id_entidad_fiscal,1) = 1 -- 1=UD 
                    and (
                        ( -- Los PI y PDI los cogemos todos
                            pce.id_colectivo in (2,3,5,6,11) -- 2=PDI, 3=PI, 5=PDI-SJ, 6=PI-SJ
                             and nvl(ded_cod,0)<>1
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
								AND tipo_miembrO NOT like '%Colaborador UD-PAS%'
                            )
                        )
						OR pce.prc_cod IN (2912,38321,935,744,39859,820,1885,24023)
                    )
                    and to_char(sysdate,'yyyymmdd') between to_char(pce.inicio_rel_fixed,'yyyymmdd') and to_char(pce.fin_rel_fixed,'yyyymmdd') -- En vigor en SYSDATE
                    and pce.id_entidad is not null -- que tenga registro de persona
                    union
                    select 
                    pce.prc_cod persona_id
                                   from scg_cg.vm_cg_personas_curso pce
                where --pce.prc_cod=8581 and
                    substr(pce.aac_curso,1,4) = (select substr(cte.datosseleccion,1,4) from integra.tga168 cte where cte.codigoseleccion = 'SGI_ACADA_ACTIVO') -- Del curso en vigor
                    and ( (nvl(pce.id_entidad_fiscal,1) = 2 and  ue_primaria_cod=299 )) --Orkestra
                    and (
                        ( -- Los PI y PDI los cogemos todos
                            pce.id_colectivo in (2,3,5,6,11) -- 2=PDI, 3=PI, 5=PDI-SJ, 6=PI-SJ
                             and nvl(ded_cod,0)<>1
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
                    )
SELECT (case
        when CODIGO_EQUIPO = 74 then 140
        when CODIGO_EQUIPO = 110 then  139
        when CODIGO_EQUIPO = 89  then     138
        when CODIGO_EQUIPO = 119 then     137
        when CODIGO_EQUIPO = 83   then    136
        when CODIGO_EQUIPO = 61   then    135
        when CODIGO_EQUIPO = 98   then    134
         when CODIGO_EQUIPO = 19   then    141
        else CODIGO_EQUIPO
        end ) grupo_id,
       CODIGO_INVESTIGADOR persona_id,
       DECODE (INVESTIGADOR_PRINCIPAL, 'SI', 'RESPONSABLE', 'MIEMBRO') rol,
       TO_CHAR (min(FECHA_INICIO_INVESTIGADOR), 'YYYY-MM-DD') fecha_inicio,
       replace(TO_CHAR (max(nvl(FECHA_FIN_INVESTIGADOR, to_date('01/01/9999','dd/mm/yyyy'))), 'YYYY-MM-DD'),'9999-01-01',null) fecha_fin
  FROM CIENTIA_DBA.V_EX_EQUIPO_MIEMBROS
  WHERE CODIGO_INVESTIGADOR in ((select persona_id from personas ) )  
and CODIGO_EQUIPO<>108--orkestra  
  group by  (case
        when CODIGO_EQUIPO = 74 then 140
        when CODIGO_EQUIPO = 110 then  139
        when CODIGO_EQUIPO = 89  then     138
        when CODIGO_EQUIPO = 119 then     137
        when CODIGO_EQUIPO = 83   then    136
        when CODIGO_EQUIPO = 61   then    135
        when CODIGO_EQUIPO = 98   then    134
         when CODIGO_EQUIPO = 19   then    141
        else CODIGO_EQUIPO
        end ), CODIGO_INVESTIGADOR,INVESTIGADOR_PRINCIPAL
  
