create or replace view vista_casos_activos as
select caso.id_caso, caso.titulo, caso.fecha_creacion, caso.fecha_modificacion,
       solicitante.nombre || ' ' || solicitante.primer_apellido as solicitante,
       gestor.nombre || ' ' || gestor.primer_apellido as gestor,
       prioridad.nombre as prioridad, estado.nombre as estado, mesa.nombre as mesa
from casos caso
join usuarios solicitante on solicitante.id_usuario = caso.id_solicitante
left join usuarios gestor on gestor.id_usuario = caso.id_gestor
join prioridades prioridad on prioridad.id_prioridad = caso.id_prioridad
join estados_caso estado on estado.id_estado_caso = caso.id_estado_caso
join categorias categoria on categoria.id_categoria = caso.id_categoria
join mesas_ayuda mesa on mesa.id_mesa = categoria.id_mesa
where estado.es_final = 'N';

create or replace view vista_cola_mesa as
select vista.*, prioridad.nivel
from vista_casos_activos vista
join casos caso on caso.id_caso = vista.id_caso
join prioridades prioridad on prioridad.id_prioridad = caso.id_prioridad;

create or replace view vista_sla_casos as
select caso.id_caso, caso.titulo, prioridad.nombre as prioridad,
       caso.fecha_creacion + prioridad.horas_respuesta / 24 as limite_respuesta,
       caso.fecha_creacion + prioridad.horas_resolucion / 24 as limite_resolucion,
       case when caso.fecha_primera_respuesta is not null and caso.fecha_primera_respuesta <= caso.fecha_creacion + prioridad.horas_respuesta / 24 then 'DENTRO' else 'PENDIENTE_O_FUERA' end as sla_respuesta,
       case when caso.fecha_cierre is not null and caso.fecha_cierre <= caso.fecha_creacion + prioridad.horas_resolucion / 24 then 'DENTRO' else 'PENDIENTE_O_FUERA' end as sla_resolucion
from casos caso join prioridades prioridad on prioridad.id_prioridad = caso.id_prioridad;

create or replace view vista_historial_casos as
select historial.id_historial, historial.id_caso, historial.campo_modificado,
       historial.valor_anterior, historial.valor_nuevo, historial.fecha,
       usuario.nombre || ' ' || usuario.primer_apellido as usuario
from historial_caso historial left join usuarios usuario on usuario.id_usuario = historial.id_usuario;

create or replace view vista_auditoria_detalle as
select auditoria.id_auditoria, auditoria.fecha_evento, auditoria.accion,
       auditoria.tabla_afectada, auditoria.id_registro, auditoria.detalle, usuario.correo as usuario
from auditoria_sistema auditoria left join usuarios usuario on usuario.id_usuario = auditoria.id_usuario;
