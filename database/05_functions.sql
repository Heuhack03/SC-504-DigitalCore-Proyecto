create or replace function f_hash_password(p_password in varchar2) return varchar2 is
  v_hash varchar2(64);
begin
  -- STANDARD_HASH se invoca como expresión SQL para compatibilidad con Oracle Cloud.
  select standard_hash(p_password, 'SHA256') into v_hash from dual;
  return v_hash;
end;
/
create or replace function f_horas_respuesta(p_id_prioridad in prioridades.id_prioridad%type) return number is v_horas prioridades.horas_respuesta%type; begin select horas_respuesta into v_horas from prioridades where id_prioridad=p_id_prioridad; return v_horas; end;
/
create or replace function f_horas_resolucion(p_id_prioridad in prioridades.id_prioridad%type) return number is v_horas prioridades.horas_resolucion%type; begin select horas_resolucion into v_horas from prioridades where id_prioridad=p_id_prioridad; return v_horas; end;
/
create or replace function f_limite_respuesta(p_id_caso in casos.id_caso%type) return date is v_limite date; begin select caso.fecha_creacion + prioridad.horas_respuesta / 24 into v_limite from casos caso join prioridades prioridad on prioridad.id_prioridad=caso.id_prioridad where caso.id_caso=p_id_caso; return v_limite; end;
/
create or replace function f_limite_resolucion(p_id_caso in casos.id_caso%type) return date is v_limite date; begin select caso.fecha_creacion + prioridad.horas_resolucion / 24 into v_limite from casos caso join prioridades prioridad on prioridad.id_prioridad=caso.id_prioridad where caso.id_caso=p_id_caso; return v_limite; end;
/
create or replace function f_sla_respuesta(p_id_caso in casos.id_caso%type) return varchar2 is v_fecha casos.fecha_primera_respuesta%type; begin select fecha_primera_respuesta into v_fecha from casos where id_caso=p_id_caso; if v_fecha is null then return 'PENDIENTE'; elsif v_fecha <= f_limite_respuesta(p_id_caso) then return 'DENTRO'; else return 'FUERA'; end if; end;
/
create or replace function f_sla_resolucion(p_id_caso in casos.id_caso%type) return varchar2 is v_fecha casos.fecha_cierre%type; begin select fecha_cierre into v_fecha from casos where id_caso=p_id_caso; if v_fecha is null then return 'PENDIENTE'; elsif v_fecha <= f_limite_resolucion(p_id_caso) then return 'DENTRO'; else return 'FUERA'; end if; end;
/
create or replace function f_caso_cerrado(p_id_caso in casos.id_caso%type) return number is v_final estados_caso.es_final%type; begin select estado.es_final into v_final from casos caso join estados_caso estado on estado.id_estado_caso=caso.id_estado_caso where caso.id_caso=p_id_caso; return case when v_final='S' then 1 else 0 end; end;
/
