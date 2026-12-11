"""
specs.py — every diagram of Unidad 5 (Diseño con Astah) and Unidad 7 (POO).

    python diagrams/specs.py                 # writes diagrams/out/*.svg
    python diagrams/specs.py --wiki <dir>    # also copies light SVGs to the wiki

The diagrams mirror the reference Astah projects (assets/astah/*.asta in the wiki):
  * MYSD — conceptual: «I» identifier, «U» unique, / derived, [m..n] multiplicity.
           Colours = grandes conceptos: k1 Clientes, k2 Bienes, k3 Facturas (k4 Proveedores, k5 Compras).
           Modelo Mini: Tabla (columnas), PK underlined in red, UK dashed blue, ! nullable, FK in green.
  * DOPO — '*' prefix marks members added in the current version, '_' static.
           Sequences start at the actor, numbered 1, 1.1, 1.1.1 … with a red L,P,A exceptions note.
Every layout is planned so that relations do not cross (the DOPO domain graph contains K3,3,
so exactly one crossing is unavoidable there).
"""

import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uml import Diagram, Sequence, standalone, text_w  # noqa: E402

D = {}


def reg(d):
    D[d.name] = d
    return d


def right(d, k):
    x, y, w, h = d.nodes[k]
    return x + w


def bottom(d, k):
    x, y, w, h = d.nodes[k]
    return y + h


def cx(d, k):
    x, y, w, h = d.nodes[k]
    return x + w / 2


def cy(d, k):
    x, y, w, h = d.nodes[k]
    return y + h / 2


# ===========================================================================
# MYSD · Empresa comercializadora
# ===========================================================================

def mysd_general():
    """0. General · Conceptos: only the concepts, one colour per gran concepto."""
    d = reg(Diagram('mysd-conceptos-general', 900, 420, 'Diseño conceptual general: grandes conceptos'))
    d.cls('Cliente', 60, 150, tone='k1', w=130, compact=True)
    d.cls('Factura', 380, 150, tone='k3', w=130, compact=True)
    d.cls('Bien', 380, 340, tone='k2', w=130, compact=True)
    d.cls('Proveedor', 720, 150, tone='k4', w=130, compact=True)
    d.cls('Compra', 720, 340, tone='k5', w=130, compact=True)
    d.edge('Cliente', 'Factura', ma='1', mb='*', label='EsDueño', arrow='>')
    d.edge('Factura', 'Bien', ma='*', mb='1..*', label='Vende', arrow='>', loff=(28, 0))
    d.edge('Compra', 'Bien', ma='*', mb='1..*', label='Adquiere', arrow='<', da=(0, 6), db=(0, 6))
    d.edge('Compra', 'Proveedor', ma='*', mb='1', label='SeHaceA', arrow='>', loff=(40, 0))
    d.edge('Proveedor', 'Bien', ma='*', mb='*', label='Ofrece', arrow='>', lpos=.42, loff=(-28, -6), db=(50, 0))
    d.note(40, 20, 'Ciclo 1 · Ventas\nGC: Clientes · Bienes · Facturas', key='c1')
    d.note(640, 20, 'Ciclo 2 · Compras\nGC: Proveedores · Compras', key='c2')
    d.anchor('c1', 'Cliente')
    d.anchor('c2', 'Proveedor')


def mysd_conceptos(name='mysd-conceptos-ventas', tags=False):
    d = reg(Diagram(name, 960, 640, 'Diseño conceptual extendido · Ciclo Ventas'))
    d.cls('Cliente', 40, 30, tone='k1', attrs=[
        '«I» tid : TipoId', '«I» nid : Entero(15)', 'nombre : Cadena(20)',
        '«U» correo : Cadena(10)[0..1]', 'telefonos : Cadena(10)[1..*]'])
    d.cls('Factura', 600, 40, tone='k3', attrs=['numero : Consecutivo', 'fecha : Fecha', '/ total : Moneda'])
    d.cls('LineaFactura', 600, 250, tone='k3', attrs=['cantidad : Cantidad', 'precioVenta : Moneda'])
    d.cls('Bien', 110, 260, tone='k2', attrs=['«I» codigo : Cadena(5)', 'nombre : Cadena(10)', 'precioVenta : Moneda'])
    d.cls('Servicio', 30, 440, tone='k2', attrs=['manoDeObra : Moneda', '/ costo : Moneda'])
    d.cls('Producto', 420, 440, tone='k2', attrs=['existencias : Cantidad', 'precioCompra : Moneda'])
    d.cls('Utiliza', 250, 560, tone='k2', attrs=['unidades : Cantidad'], compact=True)
    d.edge('Cliente', 'Factura', ma='1', mb='*', label='EsDueño', arrow='>', lpos=.55)
    d.edge('Cliente', 'Cliente', via=[(90, 205), (230, 205)], ma='*', mb='0..1', label='Recomienda', arrow='<', loff=(0, 18))
    d.edge('Factura', 'LineaFactura', kind='comp', ma='1', mb='1..*')
    d.edge('LineaFactura', 'Bien', ma='*', mb='1', label='EsDe', arrow='<')
    d.edge('Servicio', 'Bien', kind='gen', via=[(115, 410), (210, 410)])
    d.edge('Producto', 'Bien', kind='gen', via=[(520, 410), (210, 410)])
    d.edge('Servicio', 'Producto', ma='*', mb='*', label='Utiliza', arrow='>', aclass='Utiliza', loff=(0, -8))
    d.edge('Producto', 'Producto', via=[(660, 462), (660, 500)], ma='*', mb='*', label='PuedeReemplazar', arrow='>', loff=(64, 0))
    if tags:
        d.tag(40, 4, 'Clientes', 'k1').tag(312, 124, 'Telefonos', 'k1')
        d.tag(600, 14, 'Facturas', 'k3').tag(600, 224, 'LineasFactura', 'k3')
        d.tag(110, 234, 'Bienes', 'k2').tag(30, 414, 'Servicios', 'k2').tag(420, 414, 'Productos', 'k2')
        d.tag(400, 596, 'Utilizaciones', 'k2').tag(680, 530, 'Reemplazos', 'k2')
        d.tag(245, 196, 'FK en Clientes', 'k4').tag(380, 64, 'FK en Facturas', 'k4').tag(440, 300, 'FK en LineasFactura', 'k4')
        d.tag(690, 194, 'FK en LineasFactura', 'k4')
    return d


def use_cases(name, title, left, right=(), tone_of=None, col=330, step=58, gap=150):
    """Actors on the sides, use cases in one column of equal-width ellipses; each actor sits beside its
    own use cases and every line ends at the near tip of its ellipse, so no line crosses another
    ellipse. left/right: [(actor key, label, [use case names])]."""
    d = reg(Diagram(name, 900, 600, title))
    order = []
    for _, _, ucs in list(left) + list(right):
        for u in ucs:
            if u not in order:
                order.append(u)
    widest = max(max(150, text_w(u, 13.5, .62) * .96 + 46) for u in order)
    ys, y, prev = {}, 20, None
    for u in order:
        tone = tone_of(u) if tone_of else 'k2'
        if prev and tone != prev:
            y += 12
        d.usecase(u, col, y, u, w=widest, tone=tone)
        ys[u] = y + 22
        y += step
        prev = tone
    for side, actors in (('l', left), ('r', right)):
        for key, label, ucs in actors:
            ay = sum(ys[u] for u in ucs) / len(ucs) - 28
            ax = col - gap if side == 'l' else col + widest + gap
            d.actor(key, ax, ay, label)
            for u in ucs:
                tip = (col, ys[u]) if side == 'l' else (col + widest, ys[u])
                start = (ax + (16 if side == 'l' else -16), ay + 22)
                d.seg(start, tip)
    return d


GC_BIENES = ['Mantener Bien', 'Mantener Producto', 'Mantener Servicio', 'Mantener Utilizaciones',
             'Mantener Reemplazos', 'Consultar Bienes']
GC_CLIENTES = ['Mantener Cliente', 'Mantener Teléfonos', 'Consultar Clientes']
GC_FACTURAS = ['Registrar Factura', 'Registrar Línea de Factura', 'Consultar Facturas']


def mysd_funciones():
    def tone(u):
        return 'k2' if u in GC_BIENES else ('k1' if u in GC_CLIENTES else 'k3')
    use_cases('mysd-funciones', 'Diagrama de funciones · Ciclo Ventas',
              left=[('gv', 'Gerente de ventas', GC_BIENES),
                    ('ve', 'Vendedor', ['Consultar Bienes'] + GC_CLIENTES + GC_FACTURAS)],
              right=[('pr', 'Proveedor', ['Mantener Bien', 'Mantener Producto']),
                     ('cl', 'Cliente', ['Mantener Cliente', 'Mantener Teléfonos', 'Registrar Factura', 'Consultar Facturas'])],
              tone_of=tone, step=56)


def mysd_consultas():
    use_cases('mysd-consultas-gerenciales', 'Consultas gerenciales · 0. General',
              left=[('gv', 'Gerente de ventas', [
                  'Consultar el detalle de información de todos los bienes', 'Consultar las ventas por mes',
                  'Consultar los bienes más vendidos', 'Consultar los mejores clientes',
                  'Consultar los clientes que más recomiendan', 'Consultar los productos con pocas existencias'])],
              tone_of=lambda u: 'k2', col=260)
    use_cases('mysd-consultas-operativas', 'Consultas operativas · Ciclo Ventas',
              left=[('ve', 'Vendedor', [
                  'Consultar la información completa de un servicio', 'Consultar las facturas de un cliente',
                  'Consultar el detalle de una factura', 'Consultar los reemplazos de un producto']),
                    ('cl', 'Cliente', ['Consultar mis compras'])],
              tone_of=lambda u: 'k2' if u != 'Consultar mis compras' else 'k1', col=260)


def mysd_mini():
    """2. Logico · Modelo Mini, Delizia notation; FK lines are routed so that none crosses another."""
    d = reg(Diagram('mysd-modelo-mini', 1500, 560, 'Diseño lógico · Modelo Mini'))
    P, U = 'pk', 'uk'
    d.table('Clientes', 40, 60, 'Clientes', [('tid', P), ('nid', P), ('nombre', ''), ('correo!', U),
                                              ('tidRecomienda!', ''), ('nidRecomienda!', '')], 'k1')
    d.table('Telefonos', 40, 180, 'Telefonos', [('tid', P), ('nid', P), ('telefono', P)], 'k1')
    d.table('Facturas', 330, 300, 'Facturas', [('numero', P), ('fecha', ''), ('total', ''), ('tidCliente', ''), ('nidCliente', '')], 'k3')
    d.table('LineasFactura', 330, 420, 'LineasFactura', [('factura', P), ('bien', P), ('cantidad', ''), ('precioVenta', '')], 'k3')
    bx = right(d, 'LineasFactura') + 90
    d.table('Bienes', bx, 420, 'Bienes', [('codigo', P), ('nombre', ''), ('precioVenta', '')], 'k2')
    d.table('Productos', bx, 300, 'Productos', [('codigo', P), ('existencias', ''), ('precioCompra', '')], 'k2')
    d.table('Servicios', bx, 540, 'Servicios', [('codigo', P), ('manoDeObra', '')], 'k2')
    d.table('Reemplazos', bx, 180, 'Reemplazos', [('producto', P), ('reemplazo', P)], 'k2')
    ux = right(d, 'Productos') + 80
    d.table('Utilizaciones', ux, 420, 'Utilizaciones', [('servicio', P), ('producto', P), ('unidades', '')], 'k2')
    C, T, F, L = (d.nodes[k] for k in ('Clientes', 'Telefonos', 'Facturas', 'LineasFactura'))
    # Clientes: recommendation (self) and the tables that reference it
    d.edge('Clientes', 'Clientes', kind='fkg', via=[(C[0] + C[2] - 90, C[1] - 30), (C[0] + C[2] - 30, C[1] - 30)])
    d.edge('Telefonos', 'Clientes', kind='fkg', via=[(T[0] + 60, T[1] - 30)])
    d.edge('Facturas', 'Clientes', kind='fkg', via=[(F[0] + 80, C[1] + C[3] + 40)])
    d.edge('LineasFactura', 'Facturas', kind='fkg', via=[(L[0] + 80, L[1] - 30)])
    d.edge('LineasFactura', 'Bienes', kind='fkg')
    Pn, B, S, R, Ut = (d.nodes[k] for k in ('Productos', 'Bienes', 'Servicios', 'Reemplazos', 'Utilizaciones'))
    d.edge('Productos', 'Bienes', kind='fkg', via=[(B[0] + 60, B[1] - 30)])
    d.edge('Servicios', 'Bienes', kind='fkg', via=[(B[0] + 60, B[1] + B[3] + 30)])
    d.edge('Reemplazos', 'Productos', kind='fkg', via=[(R[0] + 50, Pn[1] - 30)])
    d.edge('Reemplazos', 'Productos', kind='fkg', via=[(R[0] + 150, Pn[1] - 30)])
    d.edge('Utilizaciones', 'Productos', kind='fkg', via=[(Ut[0] + 60, Pn[1] + 17)])
    d.edge('Utilizaciones', 'Servicios', kind='fkg', via=[(Ut[0] + 60, S[1] + 17)])
    d.text(40, 620, 'PK subrayada en rojo · UK subrayada en azul punteado · ! columna que admite nulos · '
           'FK en verde, de la tabla que la tiene hacia la tabla referenciada', 'u-label')


def mysd_datos():
    """3. Fisico · Datos: tables with PK/FK/UNIQUE/NULLABLE/CHECK, triggers, indexes and views."""
    d = reg(Diagram('mysd-datos', 2000, 1000, 'Diseño físico · Datos'))
    tb = lambda s: 'TABLE' if s == 't' else 'ASSOCIATIVE_TABLE'
    pk = lambda o: '{key = PK, order = %d}' % o
    fk = lambda t: '{key = FK, table = %s}' % t
    trg = lambda n, e: '+ «TRIGGER» %s() : void {event = %s}' % (n, e)
    d.cls('Clientes', 20, 40, stereo='TABLE', tone='k1', compact=True, attrs=[
        '- «PK»«CHECK» tid : CHAR(2) ' + pk(1), '- «PK» nid : NUMBER(15) ' + pk(2),
        '- «CHECK» nombre : VARCHAR(20)', '- «UNIQUE»«NULLABLE»«CHECK» correo : VARCHAR(10)',
        '- «FK»«NULLABLE»«CHECK» tidRecomienda : CHAR(2) ' + fk('Clientes'),
        '- «FK»«NULLABLE» nidRecomienda : NUMBER(15) ' + fk('Clientes')], ops=[
        trg('asignarCorreo', 'before insert'), trg('noModificarIdentificacion', 'before update'),
        trg('eliminarSinFacturas', 'before delete')])
    Cl = d.nodes['Clientes']
    d.cls('Telefonos', 20, bottom(d, 'Clientes') + 90, stereo=tb('a'), tone='k1', compact=True, attrs=[
        '- «PK»«FK» tid : CHAR(2) %s%s' % (fk('Clientes'), pk(1)), '- «PK»«FK» nid : NUMBER(15) %s%s' % (fk('Clientes'), pk(2)),
        '- «PK» telefono : VARCHAR(10) ' + pk(3)])
    fx = max(right(d, 'Clientes'), right(d, 'Telefonos')) + 120
    d.cls('Facturas', fx, 40, stereo='TABLE', tone='k3', compact=True, attrs=[
        '- «PK» numero : NUMBER(9)', '- fecha : DATE', '- «CHECK» total : NUMBER(10,2)',
        '- «FK» tidCliente : CHAR(2) ' + fk('Clientes'), '- «FK» nidCliente : NUMBER(15) ' + fk('Clientes')], ops=[
        trg('asignarNumeroFechaTotal', 'before insert'), trg('noModificarNiEliminar', 'before update or delete')])
    d.cls('LineasFactura', fx, bottom(d, 'Facturas') + 90, stereo=tb('a'), tone='k3', compact=True, attrs=[
        '- «PK»«FK» factura : NUMBER(9) %s%s' % (fk('Facturas'), pk(1)),
        '- «PK»«FK» bien : VARCHAR(5) %s%s' % (fk('Bienes'), pk(2)),
        '- «CHECK» cantidad : NUMBER(5)', '- «CHECK» precioVenta : NUMBER(10,2)'], ops=[
        trg('asignarPrecioVenta', 'before insert'), trg('actualizarTotalFactura', 'after insert'),
        trg('noModificarNiEliminar', 'before update or delete')])
    d.cls('IFacturasCliente', fx, bottom(d, 'LineasFactura') + 70, stereo='Index', tone='n', compact=True, attrs=[
        '- tidCliente : CHAR(2)', '- nidCliente : NUMBER(15)'])
    gx = max(right(d, 'Facturas'), right(d, 'LineasFactura')) + 140
    d.cls('Bienes', gx, 40, stereo='TABLE', tone='k2', compact=True, attrs=[
        '- «PK» codigo : VARCHAR(5)', '- nombre : VARCHAR(10)', '- «CHECK» precioVenta : NUMBER(10,2)'], ops=[
        trg('generarCodigo', 'before insert'), trg('precioNoDisminuye', 'before update'),
        trg('eliminarSinFacturasNiServicios', 'before delete')])
    row2 = bottom(d, 'Bienes') + 90
    d.cls('Productos', gx, row2, stereo='TABLE', tone='k2', compact=True, attrs=[
        '- «PK»«FK» codigo : VARCHAR(5) ' + fk('Bienes'), '- «CHECK» existencias : NUMBER(5)',
        '- «CHECK» precioCompra : NUMBER(10,2)'], ops=[trg('precioVentaMayor10', 'before insert')])
    row3 = bottom(d, 'Productos') + 90
    d.cls('Reemplazos', gx, row3, stereo=tb('a'), tone='k2', compact=True, attrs=[
        '- «PK»«FK» producto : VARCHAR(5) %s%s' % (fk('Productos'), pk(1)),
        '- «PK»«FK»«CHECK» reemplazo : VARCHAR(5) %s%s' % (fk('Productos'), pk(2))])
    sx = max(right(d, 'Productos'), right(d, 'Bienes'), right(d, 'Reemplazos')) + 130
    d.cls('Servicios', sx, row2, stereo='TABLE', tone='k2', compact=True, attrs=[
        '- «PK»«FK» codigo : VARCHAR(5) ' + fk('Bienes'), '- «CHECK» manoDeObra : NUMBER(10,2)'], ops=[
        trg('precioVentaMayor20', 'before insert')])
    d.cls('Utilizaciones', sx, row3, stereo=tb('a'), tone='k2', compact=True, attrs=[
        '- «PK»«FK» servicio : VARCHAR(5) %s%s' % (fk('Servicios'), pk(1)),
        '- «PK»«FK» producto : VARCHAR(5) %s%s' % (fk('Productos'), pk(2)),
        '- «CHECK» unidades : NUMBER(5)'], ops=[trg('costoProductosNoSuperaManoDeObra', 'after insert')])
    d.cls('IBienesNombre', sx, 40, stereo='Index', tone='n', compact=True, attrs=['- nombre : VARCHAR(10)'])
    vx = max(right(d, 'Servicios'), right(d, 'Utilizaciones'), right(d, 'IBienesNombre')) + 110
    d.cls('VDetalleBienes', vx, 40, stereo='View', tone='n', compact=True, attrs=[
        '- codigo : VARCHAR(5)', '- nombre : VARCHAR(10)', '- precioVenta : NUMBER(10,2)',
        '- precioCompra : NUMBER(10,2)', '- utilidad : NUMBER(10,2)'])
    d.cls('VServicioCompleto', vx, bottom(d, 'VDetalleBienes') + 50, stereo='View', tone='n', compact=True, attrs=[
        '- codigo : VARCHAR(5)', '- nombre : VARCHAR(10)', '- manoDeObra : NUMBER(10,2)',
        '- costoProductos : NUMBER(10,2)', '- costoTotal : NUMBER(10,2)', '- precioVenta : NUMBER(10,2)',
        '- utilidad : NUMBER(10,2)'])
    # relations between tables (FK), drawn without crossings
    d.edge('Clientes', 'Telefonos', ma='1', mb='1..*', da=(-Cl[2] / 2 + 60, 0), db=(-d.nodes['Telefonos'][2] / 2 + 60, 0))
    d.edge('Clientes', 'Clientes', ma='0..1', mb='*', via=[(Cl[0] + Cl[2] - 200, Cl[1] - 26), (Cl[0] + Cl[2] - 60, Cl[1] - 26)])
    d.edge('Clientes', 'Facturas', ma='1', mb='*', da=(0, 40 - Cl[3] / 2), db=(0, 40 - d.nodes['Facturas'][3] / 2))
    Fa, LF = d.nodes['Facturas'], d.nodes['LineasFactura']
    d.edge('Facturas', 'LineasFactura', ma='1', mb='1..*', da=(-Fa[2] / 2 + 60, 0), db=(-LF[2] / 2 + 60, 0))
    Bi = d.nodes['Bienes']
    d.edge('Bienes', 'LineasFactura', ma='1', mb='*', via=[(gx - 70, Bi[1] + Bi[3] - 30), (gx - 70, LF[1] + 40)])
    Pr, Se, Re, Ut = (d.nodes[k] for k in ('Productos', 'Servicios', 'Reemplazos', 'Utilizaciones'))
    d.edge('Bienes', 'Productos', ma='1', mb='0..1', da=(-Bi[2] / 2 + 80, 0), db=(-Pr[2] / 2 + 80, 0))
    d.edge('Bienes', 'Servicios', ma='1', mb='0..1', via=[(cx(d, 'Servicios'), Bi[1] + Bi[3] - 40)])
    d.edge('Productos', 'Reemplazos', ma='1', mb='*', da=(-Pr[2] / 2 + 60, 0), db=(-Re[2] / 2 + 60, 0))
    d.edge('Productos', 'Reemplazos', ma='1', mb='*', da=(-Pr[2] / 2 + 160, 0), db=(-Re[2] / 2 + 160, 0))
    d.edge('Servicios', 'Utilizaciones', ma='1', mb='*', da=(-Se[2] / 2 + 80, 0), db=(-Ut[2] / 2 + 80, 0))
    d.edge('Productos', 'Utilizaciones', ma='1', mb='*', via=[(sx - 50, Pr[1] + Pr[3] - 20), (sx - 50, Ut[1] + 50)])
    # indexes and views depend on their tables
    d.edge('IFacturasCliente', 'Facturas', kind='dep', via=[(fx - 50, cy(d, 'IFacturasCliente')), (fx - 50, Fa[1] + 70)])
    d.edge('IBienesNombre', 'Bienes', kind='dep')
    d.edge('VDetalleBienes', 'Bienes', kind='dep', via=[(vx - 40, d.nodes['VDetalleBienes'][1] + 10), (vx - 40, Bi[1] - 24),
                                                       (cx(d, 'Bienes') + 60, Bi[1] - 24)])
    d.edge('VServicioCompleto', 'Servicios', kind='dep', via=[(vx - 70, cy(d, 'VServicioCompleto')), (vx - 70, Se[1] + 40)])
    d.note(vx, bottom(d, 'VServicioCompleto') + 30, key='nv', text=
           'Las vistas unen Bienes, Productos,\nServicios y Utilizaciones; cada\níndice acelera la búsqueda por\nlas columnas que muestra.')


def pkg_box(d, key, x, y, stereo, tone, ops):
    d.cls(key, x, y, stereo=stereo, tone=tone, compact=True, ops=['+ ' + o for o in ops])


PC = {
    'PC_CLIENTES': ['ad_cliente(xTid, xNid, xNombre, xCorreo, xTel)', 'mo_cliente(xTid, xNid, xNombre, xCorreo)',
                    'el_cliente(xTid, xNid)', 'co_clientes() : SYS_REFCURSOR', 'ad_telefono(xTid, xNid, xTel)',
                    'el_telefono(xTid, xNid, xTel)', 'co_telefonos(xTid, xNid) : SYS_REFCURSOR',
                    'co_mejores_clientes() : SYS_REFCURSOR', 'co_clientes_recomiendan() : SYS_REFCURSOR'],
    'PC_FACTURAS': ['ad_factura(xTid, xNid) : NUMBER(9)', 'ad_linea(xNumero, xBien, xCantidad)',
                    'co_factura(xNumero) : SYS_REFCURSOR', 'co_facturas_cliente(xTid, xNid) : SYS_REFCURSOR',
                    'co_ventas_mes() : SYS_REFCURSOR'],
    'PC_BIENES': ['ad_producto(xCodigo, xNombre, xPrecio, xCompra, xExistencias)',
                  'ad_servicio(xCodigo, xNombre, xPrecio, xMano)', 'mo_bien(xCodigo, xNombre, xPrecio)',
                  'el_bien(xCodigo)', 'co_bienes() : SYS_REFCURSOR', 'ad_utilizacion(xServicio, xProducto, xUnidades)',
                  'el_utilizacion(xServicio, xProducto)', 'ad_reemplazo(xProducto, xReemplazo)',
                  'el_reemplazo(xProducto, xReemplazo)', 'co_servicio(xCodigo) : SYS_REFCURSOR',
                  'co_reemplazos(xProducto) : SYS_REFCURSOR', 'co_detalle_bienes() : SYS_REFCURSOR',
                  'co_bienes_mas_vendidos() : SYS_REFCURSOR', 'co_productos_pocas_existencias() : SYS_REFCURSOR'],
}
PA = {
    'PA_GERENTE_VENTAS': ['ad_producto(xCodigo, xNombre, xPrecio, xCompra, xExistencias)',
                          'ad_servicio(xCodigo, xNombre, xPrecio, xMano)', 'mo_bien(xCodigo, xNombre, xPrecio)',
                          'el_bien(xCodigo)', 'co_bienes() : SYS_REFCURSOR',
                          'ad_utilizacion(xServicio, xProducto, xUnidades)', 'el_utilizacion(xServicio, xProducto)',
                          'ad_reemplazo(xProducto, xReemplazo)', 'el_reemplazo(xProducto, xReemplazo)',
                          'co_detalle_bienes() : SYS_REFCURSOR', 'co_ventas_mes() : SYS_REFCURSOR',
                          'co_bienes_mas_vendidos() : SYS_REFCURSOR', 'co_mejores_clientes() : SYS_REFCURSOR',
                          'co_clientes_recomiendan() : SYS_REFCURSOR', 'co_productos_pocas_existencias() : SYS_REFCURSOR'],
    'PA_VENDEDOR': ['ad_cliente(xTid, xNid, xNombre, xCorreo, xTel)', 'mo_cliente(xTid, xNid, xNombre, xCorreo)',
                    'el_cliente(xTid, xNid)', 'co_clientes() : SYS_REFCURSOR', 'ad_telefono(xTid, xNid, xTel)',
                    'el_telefono(xTid, xNid, xTel)', 'co_telefonos(xTid, xNid) : SYS_REFCURSOR',
                    'ad_factura(xTid, xNid) : NUMBER(9)', 'ad_linea(xNumero, xBien, xCantidad)',
                    'co_factura(xNumero) : SYS_REFCURSOR', 'co_facturas_cliente(xTid, xNid) : SYS_REFCURSOR',
                    'co_bienes() : SYS_REFCURSOR', 'co_servicio(xCodigo) : SYS_REFCURSOR',
                    'co_reemplazos(xProducto) : SYS_REFCURSOR'],
    'PA_CLIENTE': ['mo_cliente(xTid, xNid, xNombre, xCorreo)', 'ad_telefono(xTid, xNid, xTel)',
                   'el_telefono(xTid, xNid, xTel)', 'co_telefonos(xTid, xNid) : SYS_REFCURSOR',
                   'co_factura(xNumero) : SYS_REFCURSOR', 'co_facturas_cliente(xTid, xNid) : SYS_REFCURSOR'],
    'PA_PROVEEDOR': ['ad_producto(xCodigo, xNombre, xPrecio, xCompra, xExistencias)',
                     'mo_bien(xCodigo, xNombre, xPrecio)', 'co_bienes() : SYS_REFCURSOR'],
}
PA_ACTOR = {'PA_GERENTE_VENTAS': 'Gerente de ventas', 'PA_VENDEDOR': 'Vendedor', 'PA_CLIENTE': 'Cliente',
            'PA_PROVEEDOR': 'Proveedor'}
PC_TONE = {'PC_CLIENTES': 'k1', 'PC_FACTURAS': 'k3', 'PC_BIENES': 'k2'}


def mysd_fisico():
    """3. Fisico · Componentes (one PC_ per gran concepto) and Seguridad (one PA_ per actor)."""
    d = reg(Diagram('mysd-componentes', 1200, 700, 'Diseño físico · Componentes'))
    pkg_box(d, 'PC_CLIENTES', 20, 20, 'componente PL/SQL', 'k1', PC['PC_CLIENTES'])
    pkg_box(d, 'PC_FACTURAS', 20, bottom(d, 'PC_CLIENTES') + 40, 'componente PL/SQL', 'k3', PC['PC_FACTURAS'])
    pkg_box(d, 'PC_BIENES', max(right(d, 'PC_CLIENTES'), right(d, 'PC_FACTURAS')) + 50, 20, 'componente PL/SQL', 'k2', PC['PC_BIENES'])

    d = reg(Diagram('mysd-seguridad', 1200, 900, 'Diseño físico · Seguridad'))
    y = 20
    for k in ('PA_GERENTE_VENTAS', 'PA_VENDEDOR', 'PA_CLIENTE', 'PA_PROVEEDOR'):
        pkg_box(d, k, 190, y, 'actor PL/SQL', 'k4', PA[k])
        d.actor(k + '_a', 70, cy(d, k) - 26, PA_ACTOR[k])
        d.edge(k + '_a', k)
        y = bottom(d, k) + 36

    # Overview for the slides: components in the middle, each actor beside the packages it uses.
    # PA_VENDEDOR and PA_GERENTE_VENTAS use the three components, so they sit on opposite sides.
    d = reg(Diagram('mysd-componentes-actores', 1100, 420, 'Diseño físico · Componentes y actores'))
    for k, y in (('PC_CLIENTES', 40), ('PC_FACTURAS', 170), ('PC_BIENES', 300)):
        d.cls(k, 470, y, stereo='componente PL/SQL', tone=PC_TONE[k], compact=True, w=190)
    for k, x, y in (('PA_CLIENTE', 170, 70), ('PA_VENDEDOR', 170, 250),
                    ('PA_GERENTE_VENTAS', 800, 110), ('PA_PROVEEDOR', 800, 290)):
        d.cls(k, x, y, stereo='actor PL/SQL', tone='k4', compact=True, w=200)
        ax = 70 if x < 470 else 1100
        d.actor(k + '_a', ax, cy(d, k) - 26, PA_ACTOR[k])
        d.edge(k + '_a', k)
    uses = {'PA_CLIENTE': ['PC_CLIENTES', 'PC_FACTURAS'], 'PA_VENDEDOR': ['PC_CLIENTES', 'PC_FACTURAS', 'PC_BIENES'],
            'PA_GERENTE_VENTAS': ['PC_CLIENTES', 'PC_FACTURAS', 'PC_BIENES'], 'PA_PROVEEDOR': ['PC_BIENES']}
    for k, cs in uses.items():
        for c in cs:
            d.edge(k, c, kind='dep', label='«use»' if (k, c) == ('PA_PROVEEDOR', 'PC_BIENES') else '')
    d.text(550, 400, 'Cada actor PA_ expone solo lo que su usuario puede hacer y delega en los componentes PC_.',
           'u-label', 'middle')


# ===========================================================================
# DOPO · Batalla naval
# ===========================================================================

def dopo_paquetes():
    d = reg(Diagram('dopo-paquetes', 760, 260, 'Diagrama de paquetes · Batalla N'))
    d.package('presentation', 20, 50, 230, 170, 'presentation', tone='k4',
              body=''.join('<text class="u-mem" x="%d" y="%d">%s</text>' % (44, y, t) for y, t in [
                  (110, 'BatallaNavalGUI'), (140, 'PanelTablero')]))
    d.package('domain', 390, 50, 350, 170, 'domain', tone='k1',
              body=''.join('<text class="u-mem" x="%d" y="%d">%s</text>' % (x, y, t) for x, y, t in [
                  (414, 96, 'Tablero'), (414, 122, 'Flota'), (414, 148, 'PortaAviones'), (414, 174, 'Barco'),
                  (570, 96, 'Avion'), (570, 122, 'Marino'), (570, 148, 'Posicion'),
                  (414, 200, 'BatallaNavalException')]))
    d.edge('presentation', 'domain', kind='dep', label='«use»')


def dopo_presentacion():
    d = reg(Diagram('dopo-presentacion', 1100, 560, 'Diagrama de clases · presentation'))
    d.cls('BatallaNavalGUI', 20, 120, tone='k4', attrs=[
        '- botonAtacar : JButton', '- flotas : JComboBox<String>', '- campoLongitud : JTextField',
        '- campoLatitud : JTextField', '- botonMover : JButton', '- botonConsultar : JButton', '- mensajes : JLabel'], ops=[
        '+ BatallaNavalGUI()', '- prepareElements() : void', '- prepareActions() : void',
        '- prepareElementsMenu() : void', '- prepareActionsMenu() : void', '- refresh() : void',
        '- actionAtacar() : void', '- actionMover() : void', '- actionConsultar() : void', '- actionSalir() : void',
        '- flotaSeleccionada() : Flota', '_+ main(args : String[]) : void'])
    G = d.nodes['BatallaNavalGUI']
    d.cls('JFrame', G[0] + G[2] / 2 - 50, 10, stereo='javax.swing', tone='n', compact=True, w=100)
    px = right(d, 'BatallaNavalGUI') + 130
    d.cls('PanelTablero', px, 230, tone='k4', ops=[
        '+ PanelTablero(tablero : Tablero)', '# paintComponent(g : Graphics) : void',
        '- dibujeFlota(g : Graphics, flota : Flota) : void',
        '- dibujeMaquina(g : Graphics, longitud : int, latitud : int, color : Color) : void',
        '- aPixel(coordenada : int) : int'])
    Pt = d.nodes['PanelTablero']
    d.cls('JPanel', Pt[0] + Pt[2] / 2 - 50, 10, stereo='javax.swing', tone='n', compact=True, w=100)
    d.cls('Tablero', right(d, 'PanelTablero') + 130, Pt[1] + 18, name='domain::Tablero', tone='k1', compact=True)
    Tb = d.nodes['Tablero']
    d.edge('BatallaNavalGUI', 'JFrame', kind='gen')
    d.edge('PanelTablero', 'JPanel', kind='gen')
    d.edge('BatallaNavalGUI', 'PanelTablero', kind='nav', rb='panelTablero', mb='1', db=(0, -Pt[3] / 2 + 70),
           da=(0, Pt[1] + 70 - cy(d, 'BatallaNavalGUI')))
    d.edge('PanelTablero', 'Tablero', kind='nav', rb='tablero', mb='1')
    low = max(bottom(d, 'BatallaNavalGUI'), bottom(d, 'PanelTablero')) + 50
    d.edge('BatallaNavalGUI', 'Tablero', kind='nav', rb='tablero', mb='1',
           via=[(G[0] + G[2] / 2, low), (Tb[0] + Tb[2] / 2, low)])
    d.note(Pt[0] + 40, bottom(d, 'PanelTablero') + 80,
           'La presentación solo conoce al Tablero: toda la lógica vive en domain.\nPanelTablero dibuja las flotas del tablero.')


def dopo_dominio(name='dopo-dominio-v1', version=1):
    """version 1 = inicial (TT1) · 2 = Ciclo 1 (atributos) · 3 = Ciclo 2 · 4 = final (Ciclos 3 y 4).
    Same positions as the Astah domain diagram: Flota on top, the three machines below, Posicion and
    Marino at the bottom; the only crossing (PortaAviones→Marino vs. Barco→Posicion) is unavoidable."""
    d = reg(Diagram(name, 1500, 1000, 'Diagrama de clases · domain · versión %d' % version))

    def mark(lines, since):
        """'*' marks members new in `since`; older ones lose the mark."""
        return [l if version == since else l.replace('*', '') for l in lines]

    t_attrs, t_ops, f_attrs, f_ops = [], [], ['- nombre : String'], []
    crew = lambda n: []
    statics = []
    pa_ops, b_ops, av_ops, pos_ops = [], [], [], []
    if version >= 2:
        t_attrs = mark(['*_+ MINIMO : int = -100 {readOnly}', '*_+ MAXIMO : int = 100 {readOnly}'], 2)
        f_attrs += mark(['*- codigo : String {readOnly}'], 2)
        f_ops = mark(['*+ getCodigo() : String'], 2)
        crew = lambda n: mark(['*_+ TRIPULANTES : int = %d {readOnly}' % n, '*_- puntaje : int'], 2)
        statics = mark(['*_+ getPuntaje() : int', '*_+ setPuntaje(puntaje : int) : void'], 2)
        pa_ops, b_ops, av_ops = list(statics), list(statics), list(statics)
    if version >= 3:
        t_ops = mark(['*+ flotasLlamadas(nombre : String) : int'], 3)
        f_ops = ['+ getNombre() : String'] + f_ops + mark([
            '*+ numeroMaquinas() : int', '*+ suficientesMarinos() : boolean', '*+ alias() : int',
            '*+ disponibilidadEnPortaaviones() : int', '*+ muevase(dLon : int, dLat : int) : void'], 3)
        pa_ops += mark(['*+ disponibilidad() : int'], 3)
        b_ops += mark(['*+ muevase(dLon : int, dLat : int) : void'], 3)
        pos_ops += mark(['*+ muevase(dLon : int, dLat : int) : void'], 3)
    if version >= 4:
        t_ops += ['*+ enemigas(flota : Flota) : ArrayList<Flota>']
        f_ops += ['*+ seranDestruidas(lon : int, lat : int) : ArrayList<Object>',
                  '*+ esBuenAtaque(lon : int, lat : int) : boolean',
                  '*+ enAire() : ArrayList<String>', '*+ placasEnAire() : ArrayList<String>',
                  '*+ problemaEnAire() : boolean']
        pa_ops += ['*+ esta(lon : int, lat : int) : boolean']
        b_ops += ['*+ esta(lon : int, lat : int) : boolean']
        av_ops += ['*+ isEnAire() : boolean', '*+ getPlaca() : String', '*+ esta(lon : int, lat : int) : boolean']
        pos_ops += ['*+ esta(lon : int, lat : int) : boolean']

    # ---- boxes ----
    d.cls('Tablero', 30, 20, tone='k1', attrs=t_attrs, ops=t_ops)
    d.cls('Flota', right(d, 'Tablero') + 150, 20, tone='k1', attrs=f_attrs, ops=f_ops)
    F, T = d.nodes['Flota'], d.nodes['Tablero']
    y1 = bottom(d, 'Flota') + 120
    e_pa, e_av, e_m, e_b = (F[0] + F[2] * f for f in (.12, .37, .62, .88))
    d.cls('Avion', 0, y1, tone='k2', attrs=['- placa : String', '- enAire : boolean'] + crew(2), ops=av_ops)
    A = d.nodes['Avion']
    A = (e_av - A[2] / 2, y1, A[2], A[3])
    d.parts.pop()
    d.cls('Avion', A[0], y1, tone='k2', attrs=['- placa : String', '- enAire : boolean'] + crew(2), ops=av_ops)
    d.cls('PortaAviones', 0, y1, tone='k2', attrs=['- numero : int', '- capacidad : int'] + crew(5), ops=pa_ops)
    P = d.nodes['PortaAviones']
    d.parts.pop()
    d.cls('PortaAviones', A[0] - 170 - P[2], y1, tone='k2', attrs=['- numero : int', '- capacidad : int'] + crew(5), ops=pa_ops)
    P = d.nodes['PortaAviones']
    d.cls('Barco', right(d, 'Avion') + 260, y1, tone='k2', attrs=['- numero : int'] + crew(4), ops=b_ops)
    B = d.nodes['Barco']
    y2 = max(bottom(d, k) for k in ('PortaAviones', 'Avion', 'Barco')) + 130
    d.cls('Posicion', 0, y2, tone='n', attrs=['- longitud : int', '- latitud : int'], ops=pos_ops)
    Po = d.nodes['Posicion']
    d.parts.pop()
    gap_c = (P[0] + P[2] + A[0]) / 2
    pw = max(Po[2], 300)
    d.cls('Posicion', gap_c - pw / 2, y2, tone='n', attrs=['- longitud : int', '- latitud : int'], ops=pos_ops, w=pw)
    Po = d.nodes['Posicion']
    d.cls('Marino', 0, y2, tone='k3', attrs=['- nombre : String', '- rango : int'])
    M = d.nodes['Marino']
    d.parts.pop()
    mcx = (A[0] + A[2] + B[0]) / 2
    d.cls('Marino', mcx - M[2] / 2, y2 + 20, tone='k3', attrs=['- nombre : String', '- rango : int'])
    M = d.nodes['Marino']
    if version >= 4:
        d.cls('BatallaNavalException', right(d, 'Flota') + 90, 20, tone='k5', attrs=[
            '_+ FLOTA_VACIA : String = "La flota no tiene máquinas"',
            '_+ SIN_TABLERO : String = "La flota no está en un tablero"',
            '_+ SIN_PORTAAVIONES : String = "La flota no tiene portaaviones"',
            '_+ FUERA_DEL_TABLERO : String = "La nueva posición sale del tablero [-100, 100]"',
            '_+ COORDENADAS_INVALIDAS : String = "Las coordenadas están fuera de [-100, 100]"'],
            ops=['+ BatallaNavalException(message : String)'])
        d.text(right(d, 'Flota') + 90, bottom(d, 'BatallaNavalException') + 22,
               'extends Exception · constantes con los mensajes de error', 'u-label')

    # ---- associations ----
    d.edge('Tablero', 'Flota', ra='tablero', rb='flotas', mb='*', da=(0, 30 - T[3] / 2), db=(0, 30 - F[3] / 2))
    bus = y1 - 60
    d.edge('Flota', 'PortaAviones', kind='nav', rb='portaAviones', mb='*',
           via=[(e_pa, bus), (P[0] + P[2] / 2, bus)])
    d.edge('Flota', 'Avion', kind='nav', rb='aviones', mb='*', via=[(e_av, bus + 1)])
    d.edge('Flota', 'Barco', kind='nav', rb='barcos', mb='*', via=[(e_b, bus), (B[0] + B[2] / 2, bus)])
    d.edge('Flota', 'Marino', kind='nav', rb='marinos', mb='*', via=[(e_m, bus + 30), (mcx, bus + 30)])
    d.edge('PortaAviones', 'Avion', kind='nav', rb='aviones', mb='*', da=(0, 30 - P[3] / 2), db=(0, 30 - A[3] / 2))
    d.edge('PortaAviones', 'Posicion', kind='nav', rb='ubicacion', mb='1', via=[(P[0] + P[2] - 30, y2 - 1)])
    d.edge('Avion', 'Posicion', kind='nav', rb='ubicacion', mb='1', via=[(A[0] + 30, y2 - 1)])
    d.edge('Avion', 'Marino', kind='nav', rb='piloto', mb='1',
           via=[(A[0] + A[2] - 30, M[1] + 16)])
    d.edge('Avion', 'Marino', kind='nav', rb='copiloto', mb='0..1', flip=True,
           via=[(A[0] + A[2] - 70, M[1] + M[3] - 14)])
    d.edge('Barco', 'Marino', kind='nav', rb='marinos', mb='*',
           via=[(B[0] + 40, M[1] + M[3] / 2)])
    low1 = max(bottom(d, 'Posicion'), bottom(d, 'Marino')) + 40
    low2 = low1 + 34
    d.edge('PortaAviones', 'Marino', kind='nav', rb='marinos', mb='*', flip=True,
           via=[(P[0] - 30, P[1] + 60), (P[0] - 30, low1), (mcx + 30, low1)])
    d.edge('Barco', 'Posicion', kind='nav', rb='ubicacion', mb='1',
           via=[(B[0] + B[2] + 30, B[1] + 60), (B[0] + B[2] + 30, low2), (Po[0] + Po[2] / 2, low2)])
    return d


def dopo_casos_uso():
    """Casos de uso: Jugador in the centre, one use case per method, coloured by cycle.
    Equal-width ellipses per side and lines to their near tips: no line crosses an ellipse."""
    d = reg(Diagram('dopo-casos-uso', 1300, 560, 'Casos de uso · Batalla N'))
    c2 = ['Consultar el número de máquinas', 'Verificar si hay suficientes marinos', 'Consultar el alias de la flota',
          'Consultar la disponibilidad en portaaviones', 'Mover los barcos de la flota']
    rt = [('Consultar las máquinas que serán destruidas', 'k2'), ('Verificar si es un buen ataque', 'k2'),
          ('Consultar los aviones enemigos en el aire', 'k5'), ('Verificar si hay problema en el aire', 'k5')]
    ax, ay = 600, 250
    d.actor('j', ax, ay, 'Jugador')
    wl = max(text_w(u, 13.5, .62) * .96 + 46 for u in c2)
    wr = max(text_w(u, 13.5, .62) * .96 + 46 for u, _ in rt)
    for i, u in enumerate(c2):
        y = 40 + i * 84
        d.usecase(u, ax - 170 - wl, y, u, w=wl, tone='k1')
        d.seg((ax - 16, ay + 22), (ax - 170, y + 22))
    for i, (u, t) in enumerate(rt):
        y = 82 + i * 84
        d.usecase(u, ax + 170, y, u, w=wr, tone=t)
        d.seg((ax + 16, ay + 22), (ax + 170, y + 22))
    d.note(ax + 170, 440, 'AZUL    Ciclo 2 · gestión de la flota\nVERDE   Ciclo 3 · ataque en agua\n'
           'ROSADO  Ciclo 4 · espacio aéreo\nCada caso guarda su historia de usuario\n(Como … quiero … para poder …).')


def dopo_memoria():
    """Mapa de memoria del Ciclo 1 (diagrama de objetos). Planar layout: f1 fans out to its marinos and
    aviones, pa100 sits below them pointing up; f2 keeps its barco, avión and marinos in one row."""
    d = reg(Diagram('dopo-memoria', 1900, 520, 'Mapa de memoria · Ciclo 1'))
    o = lambda key, cls, slots, tone: (key, cls, slots, tone)
    objs = {
        'john': o('john', 'Marino', ['nombre = "John Charles Roach"', 'rango = 0'], 'k3'),
        'jb100': o('jb100', 'Avion', ['placa = "JB100"', 'enAire = true'], 'k2'),
        'sperry': o('sperry', 'Marino', ['nombre = "Sperry"', 'rango = 0'], 'k3'),
        'hr100': o('hr100', 'Avion', ['placa = "HR100"', 'enAire = true'], 'k2'),
        'henry': o('henry', 'Marino', ['nombre = "Henry Reuterdahl"', 'rango = 0'], 'k3'),
        'peace': o('peace', 'Avion', ['placa = "PEACE"', 'enAire = false'], 'k5'),
        'b900': o('b900', 'Barco', ['numero = 900'], 'k2'),
        'pedrarias': o('pedrarias', 'Marino', ['nombre = "Pedrarias Dávila"', 'rango = 0'], 'k3'),
        'fernando': o('fernando', 'Marino', ['nombre = "Fernando Villamil"', 'rango = 0'], 'k3'),
    }

    def put(key, x, y, cls=None, slots=None, tone=None):
        if key in objs:
            _, cls, slots, tone = objs[key]
        d.cls(key, x, y, name='%s : %s' % (key, cls), underline=True, compact=True, tone=tone, attrs=slots)

    # f1: jb100 · sperry · hr100 in the middle row; john, pa100 and henry below (john and henry outside,
    # so f1's links to them pass beside the aircraft and pa100 points up to the three it holds)
    r2, r3 = 300, 480
    put('jb100', 270, r2)
    put('sperry', right(d, 'jb100') + 70, r2)
    put('hr100', right(d, 'sperry') + 70, r2)
    put('pa100', 0, r3, 'PortaAviones', ['numero = 100', 'capacidad = 4'], 'k2')
    P = d.nodes['pa100']
    d.parts.pop()
    put('pa100', cx(d, 'sperry') - P[2] / 2, r3, 'PortaAviones', ['numero = 100', 'capacidad = 4'], 'k2')
    put('john', 0, r3)
    J = d.nodes['john']
    d.parts.pop()
    put('john', min(20, d.nodes['pa100'][0] - 60 - J[2]), r3)
    put('henry', max(right(d, 'pa100') + 60, right(d, 'hr100') - 20), r3)
    put('f1', 0, 130, 'Flota', ['nombre = "LA GRAN FLOTA BLANCA"'], 'k1')
    F1 = d.nodes['f1']
    d.parts.pop()
    put('f1', cx(d, 'sperry') - F1[2] / 2, 130, 'Flota', ['nombre = "LA GRAN FLOTA BLANCA"'], 'k1')
    # f2: peace · b900 · fernando in the middle row, pedrarias below between b900 and fernando
    x2 = max(right(d, 'henry'), right(d, 'hr100')) + 150
    put('peace', x2, r2)
    put('b900', right(d, 'peace') + 70, r2)
    put('fernando', right(d, 'b900') + 130, r2)
    put('pedrarias', 0, r3)
    Pe = d.nodes['pedrarias']
    d.parts.pop()
    put('pedrarias', d.nodes['fernando'][0] - 30 - Pe[2] + 28, r3)
    put('f2', 0, 130, 'Flota', ['nombre = "LA GRAN ARMADA DE CASTILLA"'], 'k1')
    F2 = d.nodes['f2']
    d.parts.pop()
    put('f2', (d.nodes['peace'][0] + right(d, 'fernando')) / 2 - F2[2] / 2, 130, 'Flota',
        ['nombre = "LA GRAN ARMADA DE CASTILLA"'], 'k1')
    put('tablero', 0, 10, 'Tablero', [], 'k1')
    T = d.nodes['tablero']
    d.parts.pop()
    put('tablero', (cx(d, 'f1') + cx(d, 'f2')) / 2 - T[2] / 2, 4, 'Tablero', [], 'k1')
    links = [('tablero', 'f1', 'flotas[0]'), ('tablero', 'f2', 'flotas[1]'),
             ('f1', 'john', 'marinos[2]'), ('f1', 'jb100', 'aviones[1]'), ('f1', 'sperry', 'marinos[0]'),
             ('f1', 'hr100', 'aviones[0]'), ('f1', 'henry', 'marinos[1]'),
             ('pa100', 'jb100', 'aviones[1]'), ('pa100', 'sperry', 'marinos[0]'), ('pa100', 'hr100', 'aviones[0]'),
             ('jb100', 'john', 'piloto'), ('hr100', 'henry', 'piloto'),
             ('f2', 'peace', 'aviones[0]'), ('f2', 'b900', 'barcos[0]'), ('f2', 'pedrarias', 'marinos[0]'),
             ('f2', 'fernando', 'marinos[1]'), ('b900', 'pedrarias', 'marinos[0]')]
    routed = {
        ('f1', 'john'): [(d.nodes['john'][0] + 30, cy(d, 'f1'))],
        ('f1', 'henry'): [(right(d, 'henry') - 30, cy(d, 'f1'))],
        ('f2', 'pedrarias'): [(right(d, 'pedrarias') - 28, bottom(d, 'f2') + 20)],
    }
    for a, b, r in links:
        d.edge(a, b, kind='nav', rb=r, via=routed.get((a, b), ()))
    d.note(right(d, 'tablero') + 150, 0,
           'pa100 está al 50% de su capacidad (2 de 4 aviones).\nSperry es el capitán del portaaviones.\n'
           'Fernando no tiene asignación; peace no tiene piloto.')


# ----- Sequence diagrams ----------------------------------------------------
# Participants: tone k1 Flota/Tablero · k2 máquinas · k3 Marino · n Posicion/ArrayList · k5 excepción.

J = ('j', 'jugador : Jugador', 'actor')
F = ('f', 'f : Flota', 'k1')
EX = ('ex', 'e : BatallaNavalException', 'k5', 'new')


def throw(src, const):
    return ('new', src, 'ex', 'BatallaNavalException(%s)' % const)


def dopo_secuencias():
    S = Sequence
    reg(S('seq-numeroMaquinas', [J, F, ('av', 'aviones : ArrayList', 'n'), ('pa', 'portaAviones : ArrayList', 'n'),
                                 ('b', 'barcos : ArrayList', 'n')], [
        ('call', 'j', 'f', 'numeroMaquinas() : int', None, [
            ('call', 'f', 'av', 'size() : int', 'nAviones'),
            ('call', 'f', 'pa', 'size() : int', 'nPortaAviones'),
            ('call', 'f', 'b', 'size() : int', 'nBarcos')])],
        lpa='L,P,A\nNo lanza excepciones:\nsolo cuenta las máquinas.', title='Flota.numeroMaquinas()'))
    reg(S('seq-suficientesMarinos', [J, F, ('pa', 'portaAviones : ArrayList', 'n'), ('b', 'barcos : ArrayList', 'n'),
                                     ('av', 'aviones : ArrayList', 'n'), ('m', 'marinos : ArrayList', 'n'), EX], [
        ('call', 'j', 'f', 'suficientesMarinos() : boolean', None, [
            ('call', 'f', 'pa', 'size() : int', 'nP'),
            ('call', 'f', 'b', 'size() : int', 'nB'),
            ('call', 'f', 'av', 'size() : int', 'nA'),
            ('frag', 'opt', 'nP + nB + nA == 0', [throw('f', 'FLOTA_VACIA')]),
            ('call', 'f', 'm', 'size() : int', 'disponibles')])],
        lpa='L,P,A\nL FLOTA_VACIA', title='Flota.suficientesMarinos()', gap=130))
    reg(S('seq-alias', [J, F, ('t', 'tablero : Tablero', 'k1'), ('o', 'otra : Flota', 'k1'), EX], [
        ('call', 'j', 'f', 'alias() : int', None, [
            ('frag', 'opt', 'tablero == null', [throw('f', 'SIN_TABLERO')]),
            ('call', 'f', 't', 'flotasLlamadas(nombre) : int', 'n', [
                ('frag', 'loop', 'otra : flotas', [('call', 't', 'o', 'getNombre() : String', 'nombreOtra')])])])],
        lpa='L,P,A\nL SIN_TABLERO', title='Flota.alias()'))
    reg(S('seq-disponibilidad', [J, F, ('p', 'p : PortaAviones', 'k2'), ('a', 'aviones : ArrayList', 'n'), EX], [
        ('call', 'j', 'f', 'disponibilidadEnPortaaviones() : int', None, [
            ('frag', 'opt', 'portaAviones.isEmpty()', [throw('f', 'SIN_PORTAAVIONES')]),
            ('frag', 'loop', 'p : portaAviones', [
                ('call', 'f', 'p', 'disponibilidad() : int', 'libres', [
                    ('call', 'p', 'a', 'size() : int', 'cargados')])])])],
        lpa='L,P,A\nL SIN_PORTAAVIONES', title='Flota.disponibilidadEnPortaaviones()'))
    reg(S('seq-muevase', [J, F, ('b', 'b : Barco', 'k2'), ('u', 'ubicacion : Posicion', 'n'), EX], [
        ('call', 'j', 'f', 'muevase(dLon, dLat) : void', None, [
            ('frag', 'loop', 'b : barcos', [
                ('call', 'f', 'b', 'muevase(dLon, dLat) : void', None, [
                    ('call', 'b', 'u', 'muevase(dLon, dLat) : void', None, [
                        ('frag', 'opt', 'nueva posición fuera del tablero', [throw('u', 'FUERA_DEL_TABLERO')])])])])])],
        lpa='L,P,A\nL FUERA_DEL_TABLERO  (Posicion.muevase)\nP FUERA_DEL_TABLERO  (Barco.muevase)\n'
            'A FUERA_DEL_TABLERO  (Flota.muevase)\n  catch: ese barco no se mueve y la flota sigue',
        title='Flota.muevase(dLon, dLat)'))
    reg(S('seq-seranDestruidas', [J, F, ('p', 'p : PortaAviones', 'k2'), ('b', 'b : Barco', 'k2'), ('a', 'a : Avion', 'k2'),
                                  ('d', 'destruidas : ArrayList', 'n'), EX], [
        ('call', 'j', 'f', 'seranDestruidas(lon, lat) : ArrayList<Object>', None, [
            ('frag', 'opt', 'lon o lat fuera de [MINIMO, MAXIMO]', [throw('f', 'COORDENADAS_INVALIDAS')]),
            ('frag', 'loop', 'p : portaAviones', [
                ('call', 'f', 'p', 'esta(lon, lat) : boolean', 'afectado'),
                ('frag', 'opt', 'afectado', [('call', 'f', 'd', 'add(p) : void')])]),
            ('frag', 'loop', 'b : barcos', [
                ('call', 'f', 'b', 'esta(lon, lat) : boolean', 'afectado'),
                ('frag', 'opt', 'afectado', [('call', 'f', 'd', 'add(b) : void')])]),
            ('frag', 'loop', 'a : aviones', [
                ('call', 'f', 'a', 'isEnAire() : boolean', 'vuela'),
                ('frag', 'opt', '!vuela', [
                    ('call', 'f', 'a', 'esta(lon, lat) : boolean', 'afectado'),
                    ('frag', 'opt', 'afectado', [('call', 'f', 'd', 'add(a) : void')])])])])],
        lpa='L,P,A\nL COORDENADAS_INVALIDAS', title='Flota.seranDestruidas(lon, lat)', gap=135))
    reg(S('seq-esta', [F, ('b', 'b : Barco', 'k2'), ('u', 'ubicacion : Posicion', 'n')], [
        ('call', 'f', 'b', 'esta(lon, lat) : boolean', None, [
            ('frag', 'opt', 'ubicacion != null', [('call', 'b', 'u', 'esta(lon, lat) : boolean', 'resultado')])])],
        lpa='L,P,A\nNo lanza excepciones:\nsin ubicación retorna false.', title='Barco.esta(lon, lat)'))
    reg(S('seq-esBuenAtaque', [J, F, ('t', 'tablero : Tablero', 'k1'), ('e', 'enemiga : Flota', 'k1'), EX], [
        ('call', 'j', 'f', 'esBuenAtaque(lon, lat) : boolean', None, [
            ('frag', 'opt', 'tablero == null', [throw('f', 'SIN_TABLERO')]),
            ('call', 'f', 'f', 'seranDestruidas(lon, lat) : ArrayList<Object>', 'propias'),
            ('call', 'f', 't', 'enemigas(this) : ArrayList<Flota>', 'enemigas'),
            ('frag', 'loop', 'enemiga : enemigas', [
                ('call', 'f', 'e', 'seranDestruidas(lon, lat) : ArrayList<Object>', 'destruidas')])])],
        lpa='L,P,A\nL SIN_TABLERO\nP COORDENADAS_INVALIDAS  (de seranDestruidas)', title='Flota.esBuenAtaque(lon, lat)'))
    reg(S('seq-enAire', [J, F, ('t', 'tablero : Tablero', 'k1'), ('e', 'enemiga : Flota', 'k1'), ('a', 'a : Avion', 'k2'),
                         ('pl', 'placas : ArrayList', 'n'), EX], [
        ('call', 'j', 'f', 'enAire() : ArrayList<String>', None, [
            ('frag', 'opt', 'tablero == null', [throw('f', 'SIN_TABLERO')]),
            ('call', 'f', 't', 'enemigas(this) : ArrayList<Flota>', 'enemigas'),
            ('frag', 'loop', 'enemiga : enemigas', [
                ('call', 'f', 'e', 'placasEnAire() : ArrayList<String>', 'placasEnemiga', [
                    ('frag', 'loop', 'a : aviones', [
                        ('call', 'e', 'a', 'isEnAire() : boolean', 'vuela'),
                        ('frag', 'opt', 'vuela', [('call', 'e', 'a', 'getPlaca() : String', 'placa')])])]),
                ('call', 'f', 'pl', 'addAll(placasEnemiga) : void')])])],
        lpa='L,P,A\nL SIN_TABLERO', title='Flota.enAire()', gap=135))
    reg(S('seq-problemaEnAire', [J, F, ('en', 'enemigos : ArrayList', 'n')], [
        ('call', 'j', 'f', 'problemaEnAire() : boolean', None, [
            ('call', 'f', 'f', 'enAire() : ArrayList<String>', 'enemigos'),
            ('call', 'f', 'f', 'placasEnAire() : ArrayList<String>', 'propias'),
            ('frag', 'loop', 'placa : propias', [('call', 'f', 'en', 'contains(placa) : boolean', 'repetida')])])],
        lpa='L,P,A\nP SIN_TABLERO  (de enAire)', title='Flota.problemaEnAire()'))


# ===========================================================================
# Unidad 7 · Paradigma Orientado a Objetos (POO)
# ===========================================================================

def tree(d, parent, children, kind='gen', gap=46):
    """Children below `parent`, joined by orthogonal edges that meet in one arrowhead."""
    P = d.nodes[parent]
    px, pb = P[0] + P[2] / 2, P[1] + P[3]
    top = min(d.nodes[c][1] for c in children)
    mid = pb + (top - pb) / 2
    for c in children:
        C = d.nodes[c]
        cx = C[0] + C[2] / 2
        d.edge(c, parent, kind=kind, via=[(cx, mid), (px, mid)] if abs(cx - px) > 1 else (),
               da=(cx - (C[0] + C[2] / 2), 0))


def poo_relaciones():
    """The six relations between classes, one per cell, each with its Java keyword."""
    d = reg(Diagram('poo-relaciones', 1140, 560, 'Relaciones entre clases'))
    W = 255
    cells = [
        ('Generalización (herencia)', 'Un Circulo ES UNA Figura · extends'),
        ('Realización', 'NotificacionEmail cumple el contrato · implements'),
        ('Asociación', 'Un Estudiante conoce su Curso · atributo'),
        ('Agregación', 'El Equipo reúne Jugadores que existen sin él'),
        ('Composición', 'Las líneas nacen y mueren con su Pedido'),
        ('Dependencia', 'Reporte usa una Impresora solo en un método'),
    ]
    xs, ys = [30, 405, 780], [24, 300]
    for i, (t, sub) in enumerate(cells):
        x, y = xs[i % 3], ys[i // 3]
        d.text(x, y + 14, t, cls='u-label u-tname')
        d.text(x, y + 32, sub, cls='u-role')
    X = [x + 60 for x in xs]
    T, B = [y + 52 for y in ys], [y + 172 for y in ys]
    d.cls('Figura', X[0], T[0], italic=True, w=W, attrs=['# nombre : String'], ops=['^+ area() : double'])
    d.cls('Circulo', X[0], B[0], w=W, attrs=['- radio : double'], ops=['+ area() : double'])
    d.edge('Circulo', 'Figura', kind='gen')
    d.cls('Notificacion', X[1], T[0], stereo='interface', w=W, compact=True, ops=['+ enviar(msg : String) : void'])
    d.cls('NotificacionEmail', X[1], B[0], w=W, compact=True, ops=['+ enviar(msg : String) : void'])
    d.edge('NotificacionEmail', 'Notificacion', kind='real')
    d.cls('Estudiante', X[2], T[0], w=W, attrs=['- curso : Curso'], compact=True)
    d.cls('Curso', X[2], B[0], w=W, attrs=['- nombre : String'], compact=True)
    d.edge('Estudiante', 'Curso', kind='nav', rb='curso', mb='1')
    d.cls('Equipo', X[0], T[1], w=W, attrs=['- jugadores : List<Jugador>'], compact=True)
    d.cls('Jugador', X[0], B[1], w=W, attrs=['- nombre : String'], compact=True)
    d.edge('Equipo', 'Jugador', kind='agg', rb='jugadores', mb='0..*')
    d.cls('Pedido', X[1], T[1] + 0, w=W, attrs=['- lineas : List<LineaPedido>'], compact=True)
    d.cls('LineaPedido', X[1], B[1] + 0, w=W, attrs=['- cantidad : int'], compact=True)
    d.edge('Pedido', 'LineaPedido', kind='comp', rb='lineas', mb='1..*')
    d.cls('Reporte', X[2], T[1], w=W, compact=True, ops=['+ imprimir(i : Impresora) : void'])
    d.cls('Impresora', X[2], B[1], w=W, compact=True, ops=['+ imprimir(texto : String) : void'])
    d.edge('Reporte', 'Impresora', kind='dep', label='«use»', loff=(34, 4))


def poo_figuras():
    """Abstraction, inheritance and polymorphism: abstract Figura and three subclasses."""
    d = reg(Diagram('poo-figuras', 940, 400, 'Abstracción, herencia y polimorfismo'))
    d.cls('Figura', 330, 20, italic=True, attrs=['# nombre : String'], ops=[
        '+ Figura(nombre : String)', '^+ area() : double', '+ describir() : String'], tone='k1')
    d.cls('Circulo', 20, 250, attrs=['- radio : double'], ops=['+ Circulo(radio : double)', '+ area() : double'], tone='k2')
    d.cls('Rectangulo', 320, 250, attrs=['- base : double', '- altura : double'],
          ops=['+ Rectangulo(base : double, altura : double)', '+ area() : double'], tone='k2')
    d.cls('Triangulo', 700, 250, attrs=['- base : double', '- altura : double'],
          ops=['+ Triangulo(base : double, altura : double)', '+ area() : double'], tone='k2')
    tree(d, 'Figura', ['Circulo', 'Rectangulo', 'Triangulo'])
    d.note(640, 40, 'Figura es abstracta (cursiva):\nno se instancia; cada subclase\nimplementa area() a su manera.')


def poo_strategy():
    """Strategy: the notification channel is chosen at run time."""
    d = reg(Diagram('poo-strategy', 1000, 400, 'Patrón Strategy · canales de notificación'))
    d.cls('Notificador', 20, 40, tone='k1', attrs=['- canal : Notificacion'], ops=[
        '+ Notificador(canal : Notificacion)', '+ cambiarCanal(canal : Notificacion) : void',
        '+ avisar(mensaje : String) : void'])
    d.cls('Notificacion', 560, 64, stereo='interface', tone='k4', compact=True,
          ops=['+ enviar(mensaje : String) : void'])
    d.cls('NotificacionEmail', 400, 260, tone='k2', compact=True, ops=['+ enviar(mensaje : String) : void'])
    d.cls('NotificacionSms', 700, 260, tone='k2', compact=True, ops=['+ enviar(mensaje : String) : void'])
    tree(d, 'Notificacion', ['NotificacionEmail', 'NotificacionSms'], kind='real')
    d.edge('Notificador', 'Notificacion', kind='nav', rb='canal', mb='1')
    d.note(20, 250, 'avisar(m) delega en canal.enviar(m):\nel algoritmo se elige en tiempo de\nejecución sin cambiar Notificador.')


def poo_observer():
    """Observer: the news channel notifies every subscriber."""
    d = reg(Diagram('poo-observer', 1000, 420, 'Patrón Observer · canal de noticias'))
    d.cls('CanalNoticias', 20, 40, tone='k1', attrs=['- suscriptores : List<Suscriptor>'], ops=[
        '+ suscribir(s : Suscriptor) : void', '+ desuscribir(s : Suscriptor) : void',
        '+ publicar(noticia : String) : void'])
    d.cls('Suscriptor', 600, 64, stereo='interface', tone='k4', compact=True,
          ops=['+ actualizar(noticia : String) : void'])
    d.cls('SuscriptorCorreo', 380, 270, tone='k2', compact=True, ops=['+ actualizar(noticia : String) : void'])
    d.cls('PanelNoticias', 720, 270, tone='k2', compact=True, ops=['+ actualizar(noticia : String) : void'])
    tree(d, 'Suscriptor', ['SuscriptorCorreo', 'PanelNoticias'], kind='real')
    d.edge('CanalNoticias', 'Suscriptor', kind='agg', rb='suscriptores', mb='0..*')
    d.note(20, 260, 'publicar(n) recorre la lista y llama\ns.actualizar(n) en cada suscriptor:\nel canal no conoce las clases concretas.')


def poo_dip():
    """Dependency inversion: before (concrete dependency) and after (abstraction)."""
    d = reg(Diagram('poo-dip', 1260, 380, 'Principio de inversión de dependencias (DIP)'))
    d.text(20, 24, 'Antes: el servicio depende de una clase concreta', cls='u-label u-tname')
    d.cls('ServicioMatriculas', 20, 60, tone='k1', compact=True, ops=['+ matricular(e : Estudiante) : void'])
    d.cls('RepositorioPostgres', 34, 250, tone='k5', compact=True, ops=['+ guardar(m : Matricula) : void'])
    d.edge('ServicioMatriculas', 'RepositorioPostgres', kind='nav', rb='repositorio', mb='1')
    d.text(450, 24, 'Después: ambos dependen de una abstracción', cls='u-label u-tname')
    d.cls('ServicioMatriculas2', 450, 60, name='ServicioMatriculas', tone='k1', compact=True,
          ops=['+ matricular(e : Estudiante) : void'])
    d.cls('RepositorioMatriculas', 860, 53, stereo='interface', tone='k4', compact=True,
          ops=['+ guardar(m : Matricula) : void'])
    d.cls('RepositorioPostgres2', 700, 260, name='RepositorioPostgres', tone='k2', compact=True,
          ops=['+ guardar(m : Matricula) : void'])
    d.cls('RepositorioEnMemoria', 990, 260, tone='k2', compact=True, ops=['+ guardar(m : Matricula) : void'])
    d.edge('ServicioMatriculas2', 'RepositorioMatriculas', kind='nav', rb='repositorio', mb='1')
    tree(d, 'RepositorioMatriculas', ['RepositorioPostgres2', 'RepositorioEnMemoria'], kind='real')


def poo_capas():
    """Layered architecture: presentation → domain → persistence (as in Unit 5's packages)."""
    d = reg(Diagram('poo-capas', 1040, 250, 'Arquitectura por capas'))
    rows = [('presentacion', 'presentación', 'k4', ['VentanaMatricula', 'PanelCursos']),
            ('dominio', 'dominio', 'k1', ['Estudiante', 'Curso', 'ServicioMatriculas']),
            ('persistencia', 'persistencia', 'k2', ['RepositorioMatriculas', 'RepositorioPostgres'])]
    for i, (k, name, tone, items) in enumerate(rows):
        x = 20 + i * 350
        d.package(k, x, 40, 300, 150, name, tone=tone,
                  body=''.join('<text class="u-mem" x="%d" y="%d">%s</text>' % (x + 24, 100 + j * 28, t)
                               for j, t in enumerate(items)))
    d.edge('presentacion', 'dominio', kind='dep', label='«use»')
    d.edge('dominio', 'persistencia', kind='dep', label='«use»')


def build_all():
    mysd_general()
    mysd_consultas()
    mysd_conceptos()
    mysd_conceptos('mysd-bosquejo-logico', tags=True)
    mysd_funciones()
    mysd_mini()
    mysd_datos()
    mysd_fisico()
    dopo_paquetes()
    dopo_presentacion()
    dopo_dominio('dopo-dominio-v1', 1)
    dopo_dominio('dopo-dominio-v2', 2)
    dopo_dominio('dopo-dominio-v3', 3)
    dopo_dominio('dopo-dominio-v4', 4)
    dopo_casos_uso()
    dopo_memoria()
    dopo_secuencias()
    poo_relaciones()
    poo_figuras()
    poo_strategy()
    poo_observer()
    poo_dip()
    poo_capas()


def write_all(out, translate=None):
    """Render every diagram into `out` (.frag.svg for the slides, .svg standalone for the wiki).
    With `translate`, boxes are measured and texts written in English notation."""
    import uml
    import notation
    uml.TR = translate
    D.clear()
    build_all()
    os.makedirs(out, exist_ok=True)
    for name, d in D.items():
        m = d.markup()
        if translate:
            m = notation.tr_svg(m)
        with open(os.path.join(out, name + '.frag.svg'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(m)
        with open(os.path.join(out, name + '.svg'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(standalone(m))
    uml.TR = None
    return len(D)


if __name__ == '__main__':
    import notation
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, 'out')
    n = write_all(out)                                  # Spanish notation (original)
    write_all(os.path.join(out, 'en'), notation.tr)    # English notation (default in slides and wiki)
    print('%d diagrams written to %s (es) and %s (en)' % (n, out, os.path.join(out, 'en')))
    if '--wiki' in sys.argv:                           # kept for compatibility: the wiki now loads them
        dest = sys.argv[sys.argv.index('--wiki') + 1]  # from the slides site, so no copy is needed
        os.makedirs(dest, exist_ok=True)
        for name in D:
            shutil.copy(os.path.join(out, name + '.svg'), os.path.join(dest, name + '.svg'))
        print('Copied light SVGs to', dest)
