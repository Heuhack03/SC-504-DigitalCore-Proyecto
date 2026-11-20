create or replace trigger trg_historial_casos after update of id_estado_caso,id_prioridad,id_gestor on casos for each row
begin
  if updating('ID_ESTADO_CASO') and nvl(:old.id_estado_caso,-1)<>nvl(:new.id_estado_caso,-1) then insert into historial_caso values(seq_historial_caso.nextval,:new.id_caso,:new.id_ultimo_modificador,'ESTADO',to_char(:old.id_estado_caso),to_char(:new.id_estado_caso),sysdate); end if;
  if updating('ID_PRIORIDAD') and nvl(:old.id_prioridad,-1)<>nvl(:new.id_prioridad,-1) then insert into historial_caso values(seq_historial_caso.nextval,:new.id_caso,:new.id_ultimo_modificador,'PRIORIDAD',to_char(:old.id_prioridad),to_char(:new.id_prioridad),sysdate); end if;
  if updating('ID_GESTOR') and nvl(:old.id_gestor,-1)<>nvl(:new.id_gestor,-1) then insert into historial_caso values(seq_historial_caso.nextval,:new.id_caso,:new.id_ultimo_modificador,'GESTOR',to_char(:old.id_gestor),to_char(:new.id_gestor),sysdate); end if;
end;
/
create or replace trigger trg_proteger_historial before update or delete on historial_caso begin raise_application_error(-20002,'El historial no se puede modificar ni eliminar'); end;
/
create or replace trigger trg_proteger_auditoria before update or delete on auditoria_sistema begin raise_application_error(-20002,'La auditoria no se puede modificar ni eliminar'); end;
/
create or replace trigger trg_auditoria_casos after insert or update or delete on casos for each row
declare
  v_usuario number;
  v_id number;
  v_accion varchar2(30);
begin
  v_usuario := to_number(sys_context('userenv','client_identifier'));
  if inserting then
    v_id := :new.id_caso; v_accion := 'INSERT';
  elsif updating then
    v_id := :new.id_caso; v_accion := 'UPDATE';
  else
    v_id := :old.id_caso; v_accion := 'DELETE';
  end if;
  insert into auditoria_sistema values(seq_auditoria_sistema.nextval,v_usuario,sysdate,v_accion,'CASOS',v_id,'Cambio registrado por trigger');
exception when value_error then null;
end;
/
