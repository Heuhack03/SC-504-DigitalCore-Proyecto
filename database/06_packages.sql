create or replace package pkg_sesion as
  procedure pd_establecer_contexto(p_id_usuario in usuarios.id_usuario%type, p_resultado out number);
  procedure pd_iniciar_sesion(p_correo in usuarios.correo%type, p_password in varchar2, p_lista out sys_refcursor, p_resultado out number);
end pkg_sesion;
/
create or replace package body pkg_sesion as
  procedure pd_establecer_contexto(p_id_usuario in usuarios.id_usuario%type, p_resultado out number) is begin dbms_session.set_identifier(to_char(p_id_usuario)); p_resultado:=1; end;
  procedure pd_iniciar_sesion(p_correo in usuarios.correo%type, p_password in varchar2, p_lista out sys_refcursor, p_resultado out number) is v_id usuarios.id_usuario%type;
  begin
    select usuario.id_usuario into v_id from usuarios usuario join estados_registro estado on estado.id_estado_registro=usuario.id_estado_registro where lower(usuario.correo)=lower(p_correo) and usuario.password_hash=f_hash_password(p_password) and estado.nombre='ACTIVO';
    dbms_session.set_identifier(to_char(v_id));
    open p_lista for select usuario.id_usuario, usuario.correo, rol.nombre as rol, usuario.nombre, usuario.primer_apellido from usuarios usuario join roles rol on rol.id_rol=usuario.id_rol where usuario.id_usuario=v_id;
    p_resultado:=1;
  exception when no_data_found then p_resultado:=0; end;
end pkg_sesion;
/


create or replace package pkg_catalogos as
  procedure pd_listar_estados_registro(p_lista out sys_refcursor);
  procedure pd_listar_departamentos(p_lista out sys_refcursor);
  procedure pd_listar_roles(p_lista out sys_refcursor);
  procedure pd_listar_mesas_ayuda(p_lista out sys_refcursor);
  procedure pd_listar_tipos_caso(p_lista out sys_refcursor);
  procedure pd_listar_categorias(p_lista out sys_refcursor);
  procedure pd_listar_prioridades(p_lista out sys_refcursor);
  procedure pd_listar_estados_caso(p_lista out sys_refcursor);

  procedure pd_crear_departamento(p_nombre in departamentos.nombre%type, p_resultado out number);
  procedure pd_actualizar_departamento(p_id_departamento in departamentos.id_departamento%type, p_nombre in departamentos.nombre%type, p_resultado out number);
  procedure pd_desactivar_departamento(p_id_departamento in departamentos.id_departamento%type, p_resultado out number);
  procedure pd_reactivar_departamento(p_id_departamento in departamentos.id_departamento%type, p_resultado out number);
  procedure pd_eliminar_departamento(p_id_departamento in departamentos.id_departamento%type, p_resultado out number);

  procedure pd_crear_categoria(p_id_mesa in categorias.id_mesa%type, p_nombre in categorias.nombre%type, p_descripcion in categorias.descripcion%type, p_resultado out number);
  procedure pd_actualizar_categoria(p_id_categoria in categorias.id_categoria%type, p_nombre in categorias.nombre%type, p_descripcion in categorias.descripcion%type, p_resultado out number);
  procedure pd_desactivar_categoria(p_id_categoria in categorias.id_categoria%type, p_resultado out number);
end pkg_catalogos;
/


create or replace package pkg_casos as
  procedure pd_crear_usuario(p_id_rol in usuarios.id_rol%type,p_id_departamento in usuarios.id_departamento%type,p_id_mesa in usuarios.id_mesa%type,p_cedula in usuarios.cedula%type,p_nombre in usuarios.nombre%type,p_primer_apellido in usuarios.primer_apellido%type,p_segundo_apellido in usuarios.segundo_apellido%type,p_correo in usuarios.correo%type,p_telefono in usuarios.telefono%type,p_password in varchar2,p_resultado out number);
  procedure pd_actualizar_usuario(p_id_usuario in usuarios.id_usuario%type,p_id_rol in usuarios.id_rol%type,p_id_departamento in usuarios.id_departamento%type,p_id_mesa in usuarios.id_mesa%type,p_telefono in usuarios.telefono%type,p_resultado out number);
  procedure pd_desactivar_usuario(p_id_usuario in usuarios.id_usuario%type,p_resultado out number);
  procedure pd_reactivar_usuario(p_id_usuario in usuarios.id_usuario%type,p_resultado out number);
  procedure pd_eliminar_usuario(p_id_usuario in usuarios.id_usuario%type,p_resultado out number);
  procedure pd_listar_usuarios(p_lista out sys_refcursor);
  procedure pd_crear_caso(p_id_tipo_caso in casos.id_tipo_caso%type,p_id_categoria in casos.id_categoria%type,p_id_prioridad in casos.id_prioridad%type,p_id_solicitante in casos.id_solicitante%type,p_titulo in casos.titulo%type,p_descripcion in casos.descripcion%type,p_resultado out number);
  procedure pd_tomar_caso(p_id_caso in casos.id_caso%type,p_id_gestor in casos.id_gestor%type,p_resultado out number);
  procedure pd_cambiar_estado_caso(p_id_caso in casos.id_caso%type,p_id_estado_caso in casos.id_estado_caso%type,p_id_usuario in usuarios.id_usuario%type,p_resultado out number);
  procedure pd_agregar_comentario(p_id_caso in comentarios_caso.id_caso%type,p_id_usuario in comentarios_caso.id_usuario%type,p_comentario in comentarios_caso.comentario%type,p_es_interno in comentarios_caso.es_interno%type,p_resultado out number);
  procedure pd_registrar_encuesta(p_id_caso in encuestas_satisfaccion.id_caso%type,p_calificacion in encuestas_satisfaccion.calificacion%type,p_comentario in encuestas_satisfaccion.comentario%type,p_resultado out number);
  procedure pd_listar_casos_solicitante(p_id_solicitante in casos.id_solicitante%type,p_lista out sys_refcursor);
  procedure pd_listar_cola_mesa(p_id_mesa in mesas_ayuda.id_mesa%type,p_lista out sys_refcursor);
  procedure pd_listar_comentarios(p_id_caso in comentarios_caso.id_caso%type,p_lista out sys_refcursor);
  procedure pd_listar_historial(p_id_caso in historial_caso.id_caso%type,p_lista out sys_refcursor);
  procedure pd_listar_auditoria(p_lista out sys_refcursor);
end pkg_casos;
/
create or replace package body pkg_casos as
  cursor c_usuarios is select id_usuario from usuarios;
  cursor c_casos_activos is select id_caso from vista_casos_activos;
  cursor c_casos_mesa(p_id_mesa number) is select caso.id_caso from casos caso join categorias categoria on categoria.id_categoria=caso.id_categoria where categoria.id_mesa=p_id_mesa;
  cursor c_comentarios(p_id_caso number) is select id_comentario from comentarios_caso where id_caso=p_id_caso;
  cursor c_historial(p_id_caso number) is select id_historial from historial_caso where id_caso=p_id_caso;
  cursor c_auditoria is select id_auditoria from auditoria_sistema;
  cursor c_prioridades is select id_prioridad from prioridades;
  cursor c_categorias is select id_categoria from categorias;
  procedure pd_crear_usuario(p_id_rol in usuarios.id_rol%type,p_id_departamento in usuarios.id_departamento%type,p_id_mesa in usuarios.id_mesa%type,p_cedula in usuarios.cedula%type,p_nombre in usuarios.nombre%type,p_primer_apellido in usuarios.primer_apellido%type,p_segundo_apellido in usuarios.segundo_apellido%type,p_correo in usuarios.correo%type,p_telefono in usuarios.telefono%type,p_password in varchar2,p_resultado out number) is begin insert into usuarios values(seq_usuarios.nextval,p_id_rol,p_id_departamento,p_id_mesa,1,p_cedula,p_nombre,p_primer_apellido,p_segundo_apellido,lower(p_correo),p_telefono,f_hash_password(p_password),sysdate);commit;p_resultado:=1;exception when others then rollback;p_resultado:=0;raise;end;
  procedure pd_actualizar_usuario(p_id_usuario in usuarios.id_usuario%type,p_id_rol in usuarios.id_rol%type,p_id_departamento in usuarios.id_departamento%type,p_id_mesa in usuarios.id_mesa%type,p_telefono in usuarios.telefono%type,p_resultado out number) is begin update usuarios set id_rol=p_id_rol,id_departamento=p_id_departamento,id_mesa=p_id_mesa,telefono=p_telefono where id_usuario=p_id_usuario;if sql%rowcount=0 then raise_application_error(-20001,'Usuario no existe');end if;commit;p_resultado:=1;exception when others then rollback;p_resultado:=0;raise;end;
  procedure pd_desactivar_usuario(p_id_usuario in usuarios.id_usuario%type,p_resultado out number) is begin update usuarios set id_estado_registro=2 where id_usuario=p_id_usuario;if sql%rowcount=0 then raise_application_error(-20001,'Usuario no existe');end if;commit;p_resultado:=1;exception when others then rollback;p_resultado:=0;raise;end;
  procedure pd_reactivar_usuario(p_id_usuario in usuarios.id_usuario%type,p_resultado out number) is begin update usuarios set id_estado_registro=1 where id_usuario=p_id_usuario;if sql%rowcount=0 then raise_application_error(-20001,'Usuario no existe');end if;commit;p_resultado:=1;exception when others then rollback;p_resultado:=0;raise;end;
  procedure pd_eliminar_usuario(p_id_usuario in usuarios.id_usuario%type,p_resultado out number) is v_referencias number; begin
    select
      (select count(*) from auditoria_sistema where id_usuario=p_id_usuario) +
      (select count(*) from casos where id_gestor=p_id_usuario) +
      (select count(*) from casos where id_ultimo_modificador=p_id_usuario) +
      (select count(*) from casos where id_solicitante=p_id_usuario) +
      (select count(*) from comentarios_caso where id_usuario=p_id_usuario) +
      (select count(*) from historial_caso where id_usuario=p_id_usuario)
    into v_referencias
    from dual;

    if v_referencias>0 then
      raise_application_error(-20002,'No se puede eliminar el usuario porque tiene registros asociados.');
    end if;

    delete from usuarios where id_usuario=p_id_usuario;
    if sql%rowcount=0 then raise_application_error(-20001,'Usuario no existe');end if;
    commit;
    p_resultado:=1;
    exception when others then rollback;p_resultado:=0;raise;
  end;

  procedure pd_listar_usuarios(p_lista out sys_refcursor) is begin open p_lista for select usuario.id_usuario,usuario.correo,usuario.nombre,usuario.primer_apellido,rol.nombre as rol,departamento.nombre as departamento,mesa.nombre as mesa,estado.nombre as estado from usuarios usuario join roles rol on rol.id_rol=usuario.id_rol join departamentos departamento on departamento.id_departamento=usuario.id_departamento left join mesas_ayuda mesa on mesa.id_mesa=usuario.id_mesa join estados_registro estado on estado.id_estado_registro=usuario.id_estado_registro order by usuario.nombre;end;
  procedure pd_crear_caso(p_id_tipo_caso in casos.id_tipo_caso%type,p_id_categoria in casos.id_categoria%type,p_id_prioridad in casos.id_prioridad%type,p_id_solicitante in casos.id_solicitante%type,p_titulo in casos.titulo%type,p_descripcion in casos.descripcion%type,p_resultado out number) is v_mesa categorias.id_mesa%type; begin select id_mesa into v_mesa from categorias where id_categoria=p_id_categoria; insert into casos values(seq_casos.nextval,p_id_tipo_caso,p_id_categoria,p_id_prioridad,1,p_id_solicitante,null,p_id_solicitante,p_titulo,p_descripcion,sysdate,null,null,sysdate);commit;p_resultado:=1;exception when others then rollback;p_resultado:=0;raise;end;
  procedure pd_tomar_caso(p_id_caso in casos.id_caso%type,p_id_gestor in casos.id_gestor%type,p_resultado out number) is v_mesa_caso number;v_mesa_gestor number; begin select categoria.id_mesa into v_mesa_caso from casos caso join categorias categoria on categoria.id_categoria=caso.id_categoria where caso.id_caso=p_id_caso;select id_mesa into v_mesa_gestor from usuarios where id_usuario=p_id_gestor;if v_mesa_caso<>v_mesa_gestor then raise_application_error(-20001,'El gestor no pertenece a la mesa del caso');end if;update casos set id_gestor=p_id_gestor,fecha_primera_respuesta=nvl(fecha_primera_respuesta,sysdate),fecha_modificacion=sysdate,id_ultimo_modificador=p_id_gestor where id_caso=p_id_caso;commit;p_resultado:=1;exception when others then rollback;p_resultado:=0;raise;end;
  procedure pd_cambiar_estado_caso(p_id_caso in casos.id_caso%type,p_id_estado_caso in casos.id_estado_caso%type,p_id_usuario in usuarios.id_usuario%type,p_resultado out number) is v_final estados_caso.es_final%type; begin select es_final into v_final from estados_caso where id_estado_caso=p_id_estado_caso;update casos set id_estado_caso=p_id_estado_caso,id_ultimo_modificador=p_id_usuario,fecha_modificacion=sysdate,fecha_cierre=case when v_final='S' then sysdate else null end where id_caso=p_id_caso;if sql%rowcount=0 then raise_application_error(-20001,'Caso no existe');end if;commit;p_resultado:=1;exception when others then rollback;p_resultado:=0;raise;end;
  procedure pd_agregar_comentario(p_id_caso in comentarios_caso.id_caso%type,p_id_usuario in comentarios_caso.id_usuario%type,p_comentario in comentarios_caso.comentario%type,p_es_interno in comentarios_caso.es_interno%type,p_resultado out number) is begin insert into comentarios_caso values(seq_comentarios_caso.nextval,p_id_caso,p_id_usuario,p_comentario,p_es_interno,sysdate);commit;p_resultado:=1;exception when others then rollback;p_resultado:=0;raise;end;
  procedure pd_registrar_encuesta(p_id_caso in encuestas_satisfaccion.id_caso%type,p_calificacion in encuestas_satisfaccion.calificacion%type,p_comentario in encuestas_satisfaccion.comentario%type,p_resultado out number) is begin if f_caso_cerrado(p_id_caso)=0 then raise_application_error(-20001,'La encuesta solo se registra al cerrar el caso');end if;insert into encuestas_satisfaccion values(p_id_caso,p_calificacion,p_comentario,sysdate);commit;p_resultado:=1;exception when others then rollback;p_resultado:=0;raise;end;
  procedure pd_listar_casos_solicitante(p_id_solicitante in casos.id_solicitante%type,p_lista out sys_refcursor) is begin open p_lista for select * from vista_casos_activos where solicitante is not null and id_caso in (select id_caso from casos where id_solicitante=p_id_solicitante) order by fecha_creacion desc;end;
  procedure pd_listar_cola_mesa(p_id_mesa in mesas_ayuda.id_mesa%type,p_lista out sys_refcursor) is begin open p_lista for select * from vista_cola_mesa where mesa=(select nombre from mesas_ayuda where id_mesa=p_id_mesa) order by nivel,fecha_creacion;end;
  procedure pd_listar_comentarios(p_id_caso in comentarios_caso.id_caso%type,p_lista out sys_refcursor) is begin open p_lista for select comentario.id_comentario,comentario.comentario,comentario.es_interno,comentario.fecha,usuario.correo from comentarios_caso comentario join usuarios usuario on usuario.id_usuario=comentario.id_usuario where comentario.id_caso=p_id_caso order by comentario.fecha;end;
  procedure pd_listar_historial(p_id_caso in historial_caso.id_caso%type,p_lista out sys_refcursor) is begin open p_lista for select * from vista_historial_casos where id_caso=p_id_caso order by fecha;end;
  procedure pd_listar_auditoria(p_lista out sys_refcursor) is begin open p_lista for select * from vista_auditoria_detalle order by fecha_evento desc;end;
end pkg_casos;
/
create or replace package body pkg_catalogos as
  procedure pd_listar_estados_registro(p_lista out sys_refcursor) is begin open p_lista for select * from estados_registro order by nombre; end;
  procedure pd_listar_departamentos(p_lista out sys_refcursor) is begin open p_lista for select departamento.id_departamento,departamento.nombre,estado.nombre as estado from departamentos departamento join estados_registro estado on estado.id_estado_registro=departamento.id_estado_registro order by departamento.nombre; end;
  procedure pd_listar_roles(p_lista out sys_refcursor) is begin open p_lista for select rol.id_rol,rol.nombre,rol.descripcion,estado.nombre as estado from roles rol join estados_registro estado on estado.id_estado_registro=rol.id_estado_registro order by rol.nombre; end;
  procedure pd_listar_mesas_ayuda(p_lista out sys_refcursor) is begin open p_lista for select mesa.id_mesa,mesa.nombre,mesa.descripcion,estado.nombre as estado from mesas_ayuda mesa join estados_registro estado on estado.id_estado_registro=mesa.id_estado_registro order by mesa.nombre; end;
  procedure pd_listar_tipos_caso(p_lista out sys_refcursor) is begin open p_lista for select tipo.id_tipo_caso,tipo.nombre,tipo.descripcion,estado.nombre as estado from tipos_caso tipo join estados_registro estado on estado.id_estado_registro=tipo.id_estado_registro order by tipo.nombre; end;
  procedure pd_listar_categorias(p_lista out sys_refcursor) is begin open p_lista for select categoria.id_categoria,categoria.nombre,categoria.descripcion,mesa.nombre as mesa,estado.nombre as estado from categorias categoria join mesas_ayuda mesa on mesa.id_mesa=categoria.id_mesa join estados_registro estado on estado.id_estado_registro=categoria.id_estado_registro order by mesa.nombre,categoria.nombre; end;
  procedure pd_listar_prioridades(p_lista out sys_refcursor) is begin open p_lista for select prioridad.id_prioridad,prioridad.nombre,prioridad.nivel,prioridad.horas_respuesta,prioridad.horas_resolucion,estado.nombre as estado from prioridades prioridad join estados_registro estado on estado.id_estado_registro=prioridad.id_estado_registro order by prioridad.nivel; end;
  procedure pd_listar_estados_caso(p_lista out sys_refcursor) is begin open p_lista for select estado_caso.id_estado_caso,estado_caso.nombre,estado_caso.es_final,estado.nombre as estado from estados_caso estado_caso join estados_registro estado on estado.id_estado_registro=estado_caso.id_estado_registro order by estado_caso.nombre; end;
  procedure pd_crear_departamento(p_nombre in departamentos.nombre%type,p_resultado out number) is begin insert into departamentos values(seq_departamentos.nextval,1,p_nombre);commit;p_resultado:=1;exception when others then rollback;p_resultado:=0;raise;end;
  procedure pd_actualizar_departamento(p_id_departamento in departamentos.id_departamento%type,p_nombre in departamentos.nombre%type,p_resultado out number) is begin update departamentos set nombre=p_nombre where id_departamento=p_id_departamento;if sql%rowcount=0 then raise_application_error(-20001,'Departamento no existe');end if;commit;p_resultado:=1;exception when others then rollback;p_resultado:=0;raise;end;
  procedure pd_desactivar_departamento(p_id_departamento in departamentos.id_departamento%type,p_resultado out number) is begin update departamentos set id_estado_registro=2 where id_departamento=p_id_departamento;if sql%rowcount=0 then raise_application_error(-20001,'Departamento no existe');end if;commit;p_resultado:=1;exception when others then rollback;p_resultado:=0;raise;end;
  procedure pd_reactivar_departamento(p_id_departamento in departamentos.id_departamento%type,p_resultado out number) is begin update departamentos set id_estado_registro=1 where id_departamento=p_id_departamento;if sql%rowcount=0 then raise_application_error(-20001,'Departamento no existe');end if;commit;p_resultado:=1;exception when others then rollback;p_resultado:=0;raise;end;
  procedure pd_eliminar_departamento(p_id_departamento in departamentos.id_departamento%type,p_resultado out number) is v_usuarios number; begin select count(*) into v_usuarios from usuarios where id_departamento=p_id_departamento;if v_usuarios>0 then raise_application_error(-20002,'No se puede eliminar el departamento porque tiene usuarios asociados.');end if;delete from departamentos where id_departamento=p_id_departamento;if sql%rowcount=0 then raise_application_error(-20001,'Departamento no existe');end if;commit;p_resultado:=1;exception when others then rollback;p_resultado:=0;raise;end;
  procedure pd_crear_categoria(p_id_mesa in categorias.id_mesa%type,p_nombre in categorias.nombre%type,p_descripcion in categorias.descripcion%type,p_resultado out number) is begin insert into categorias values(seq_categorias.nextval,p_id_mesa,1,p_nombre,p_descripcion);commit;p_resultado:=1;exception when others then rollback;p_resultado:=0;raise;end;
  procedure pd_actualizar_categoria(p_id_categoria in categorias.id_categoria%type,p_nombre in categorias.nombre%type,p_descripcion in categorias.descripcion%type,p_resultado out number) is begin update categorias set nombre=p_nombre,descripcion=p_descripcion where id_categoria=p_id_categoria;if sql%rowcount=0 then raise_application_error(-20001,'Categoria no existe');end if;commit;p_resultado:=1;exception when others then rollback;p_resultado:=0;raise;end;
  procedure pd_desactivar_categoria(p_id_categoria in categorias.id_categoria%type,p_resultado out number) is begin update categorias set id_estado_registro=2 where id_categoria=p_id_categoria;if sql%rowcount=0 then raise_application_error(-20001,'Categoria no existe');end if;commit;p_resultado:=1;exception when others then rollback;p_resultado:=0;raise;end;
end pkg_catalogos;
/
