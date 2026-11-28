import { Component, OnDestroy, OnInit } from '@angular/core';
import { Subscription, forkJoin, interval, startWith, switchMap } from 'rxjs';
import { ApiService } from '../core/api.service';
import { Dispositivo, ErrorApi, EstadoTelemetria, EventoIot, PaginaEventos, PuntoSerie } from '../core/modelos';

/**
 * Dashboard de la fuente IoT (P06). El cliente no recibe MQTT: cada pocos segundos pide a la API el estado de
 * los dispositivos, la bitacora de eventos y la serie del sensor elegido (lectura periodica autorizada con el
 * token). Quien decide si un dispositivo esta EN_LINEA o SIN_SENAL es la API; aqui solo se muestra.
 */
@Component({
  selector: 'app-dashboard',
  templateUrl: './dashboard.component.html'
})
export class DashboardComponent implements OnInit, OnDestroy {
  readonly refrescoSegundos = 5;
  readonly ancho = 720;
  readonly alto = 240;

  fuente: EstadoTelemetria | null = null;
  dispositivos: Dispositivo[] = [];
  eventos: PaginaEventos = { contenido: [], pagina: 0, tamano: 12, total: 0 };
  serie: PuntoSerie[] = [];
  seleccionado: Dispositivo | null = null;
  minutos = 15;
  filtroEstado = '';
  pausado = false;
  ultimaActualizacion: Date | null = null;
  error: ErrorApi | null = null;

  private suscripcion?: Subscription;

  constructor(private api: ApiService) {}

  ngOnInit(): void {
    this.suscripcion = interval(this.refrescoSegundos * 1000).pipe(
      startWith(0),
      switchMap(() => forkJoin({
        fuente: this.api.estadoTelemetria(),
        dispositivos: this.api.dispositivos(),
        eventos: this.api.eventos({ estado: this.filtroEstado, pagina: 0, tamano: this.eventos.tamano })
      }))
    ).subscribe({
      next: ({ fuente, dispositivos, eventos }) => {
        if (this.pausado) {
          return;
        }
        this.fuente = fuente;
        this.dispositivos = dispositivos;
        this.eventos = eventos;
        this.error = null;
        this.ultimaActualizacion = new Date();
        if (!this.seleccionado) {
          this.seleccionado = dispositivos.find((d) => d.estado !== 'INACTIVO') ?? dispositivos[0] ?? null;
        } else {
          this.seleccionado = dispositivos.find((d) => d.sensorId === this.seleccionado?.sensorId) ?? this.seleccionado;
        }
        this.cargarSerie();
      },
      error: (e) => (this.error = ApiService.comoError(e))
    });
  }

  ngOnDestroy(): void {
    this.suscripcion?.unsubscribe();
  }

  get resumen(): { enLinea: number; sinSenal: number; rechazados: number; alertas: number } {
    return {
      enLinea: this.dispositivos.filter((d) => d.estado === 'EN_LINEA').length,
      sinSenal: this.dispositivos.filter((d) => d.estado === 'SIN_SENAL' || d.estado === 'DESCONECTADO').length,
      rechazados: this.dispositivos.reduce((n, d) => n + d.eventosRechazados, 0),
      alertas: this.dispositivos.reduce((n, d) => n + d.alertasPendientes, 0)
    };
  }

  seleccionar(d: Dispositivo): void {
    this.seleccionado = d;
    this.cargarSerie();
  }

  cambiarVentana(minutos: number): void {
    this.minutos = minutos;
    this.cargarSerie();
  }

  cambiarFiltro(): void {
    this.api.eventos({ estado: this.filtroEstado, pagina: 0, tamano: this.eventos.tamano }).subscribe({
      next: (p) => (this.eventos = p),
      error: (e) => (this.error = ApiService.comoError(e))
    });
  }

  cargarSerie(): void {
    if (!this.seleccionado) {
      return;
    }
    this.api.serie(this.seleccionado.sensorId, this.minutos).subscribe({
      next: (s) => (this.serie = s),
      error: (e) => (this.error = ApiService.comoError(e))
    });
  }

  textoEstado(d: Dispositivo): string {
    switch (d.estado) {
      case 'EN_LINEA': return 'en linea';
      case 'SIN_SENAL': return `sin senal (${this.duracion(d.segundosSinSenal ?? 0)})`;
      case 'DESCONECTADO': return 'desconectado (aviso del dispositivo)';
      case 'SIN_DATOS': return 'sin datos aun';
      default: return 'inactivo';
    }
  }

  duracion(segundos: number): string {
    if (segundos < 90) {
      return `${segundos} s`;
    }
    if (segundos < 5400) {
      return `${Math.round(segundos / 60)} min`;
    }
    return `${(segundos / 3600).toFixed(1)} h`;
  }

  describe(e: EventoIot): string {
    if (e.estado === 'desconexion') {
      return e.motivo ?? 'desconexion';
    }
    const valor = e.valorRecibido !== undefined ? `${e.valorRecibido} ${e.unidad ?? ''}`.trim() : '';
    if (e.estado === 'rechazado') {
      return `${valor} - ${e.motivo}`;
    }
    return e.alerta ? `${valor} - alerta ${e.alerta}` : `${valor} - en rango`;
  }

  // ---- grafica SVG sin dependencias: suficiente para una serie de hasta 120 puntos
  get escala(): { minY: number; maxY: number; minX: number; maxX: number } | null {
    if (this.serie.length === 0) {
      return null;
    }
    const valores = this.serie.map((p) => p.valor);
    const umbrales = [this.seleccionado?.umbralMinimo, this.seleccionado?.umbralMaximo].filter((u): u is number => u !== undefined);
    let minY = Math.min(...valores, ...umbrales);
    let maxY = Math.max(...valores, ...umbrales);
    if (minY === maxY) {
      minY -= 1;
      maxY += 1;
    }
    const margen = (maxY - minY) * 0.1;
    const tiempos = this.serie.map((p) => new Date(p.instante).getTime());
    const minX = Math.min(...tiempos);
    const maxX = Math.max(...tiempos, minX + 1000);
    return { minY: minY - margen, maxY: maxY + margen, minX, maxX };
  }

  x(instante: string): number {
    const e = this.escala;
    if (!e) {
      return 0;
    }
    return 48 + ((new Date(instante).getTime() - e.minX) / (e.maxX - e.minX)) * (this.ancho - 60);
  }

  y(valor: number): number {
    const e = this.escala;
    if (!e) {
      return 0;
    }
    return 12 + (1 - (valor - e.minY) / (e.maxY - e.minY)) * (this.alto - 40);
  }

  get trazo(): string {
    return this.serie.map((p, i) => `${i === 0 ? 'M' : 'L'}${this.x(p.instante).toFixed(1)},${this.y(p.valor).toFixed(1)}`).join(' ');
  }

  get marcasY(): number[] {
    const e = this.escala;
    if (!e) {
      return [];
    }
    return [0, 0.25, 0.5, 0.75, 1].map((f) => e.minY + f * (e.maxY - e.minY));
  }

  get marcasX(): string[] {
    const e = this.escala;
    if (!e) {
      return [];
    }
    return [0, 0.5, 1].map((f) => new Date(e.minX + f * (e.maxX - e.minX)).toISOString());
  }
}
