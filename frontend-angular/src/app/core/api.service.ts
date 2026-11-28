import { HttpClient, HttpErrorResponse, HttpParams } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';
import {
  Alerta, Anotacion, CambioAtencion, Dispositivo, ErrorApi, EstadoTelemetria, Lectura, NuevaAnotacion, NuevaLectura,
  PaginaAlertas, PaginaAnotaciones, PaginaEventos, PaginaLecturas, PuntoSerie, Sensor, Sesion, Zona
} from './modelos';

/**
 * Unico punto del cliente que conoce las rutas de la API. La base es relativa (/api): en desarrollo
 * la resuelve proxy.conf.json hacia http://localhost:8081 y en produccion el servidor que publique el cliente.
 */
@Injectable({ providedIn: 'root' })
export class ApiService {
  private readonly base = '/api';

  constructor(private http: HttpClient) {}

  login(usuario: string, contrasena: string): Observable<Sesion> {
    return this.http.post<Sesion>(`${this.base}/auth/login`, { usuario, contrasena });
  }

  zonas(): Observable<Zona[]> {
    return this.http.get<Zona[]>(`${this.base}/zonas`);
  }

  sensores(soloActivos = true): Observable<Sensor[]> {
    return this.http.get<Sensor[]>(`${this.base}/sensores`, { params: new HttpParams().set('activo', soloActivos) });
  }

  lecturas(filtros: { sensorId?: number; zonaId?: number; origen?: string; pagina?: number; tamano?: number }): Observable<PaginaLecturas> {
    return this.http.get<PaginaLecturas>(`${this.base}/lecturas`, { params: this.parametros(filtros) });
  }

  registrarLectura(nueva: NuevaLectura): Observable<Lectura> {
    return this.http.post<Lectura>(`${this.base}/lecturas`, nueva);
  }

  alertas(filtros: { nivel?: string; atendida?: boolean; zonaId?: number | null; pagina?: number; tamano?: number }): Observable<PaginaAlertas> {
    return this.http.get<PaginaAlertas>(`${this.base}/alertas`, { params: this.parametros(filtros) });
  }

  /** Cambio de estado de la alerta: true la marca como atendida, false la reabre. Solo RESPONSABLE; la API lo comprueba. */
  cambiarAtencion(id: number, atendida: boolean): Observable<Alerta> {
    const cambio: CambioAtencion = { atendida };
    return this.http.patch<Alerta>(`${this.base}/alertas/${id}`, cambio);
  }

  anotaciones(filtros: { zonaId?: number | null; pagina?: number; tamano?: number }): Observable<PaginaAnotaciones> {
    return this.http.get<PaginaAnotaciones>(`${this.base}/anotaciones`, { params: this.parametros(filtros) });
  }

  registrarAnotacion(nueva: NuevaAnotacion): Observable<Anotacion> {
    return this.http.post<Anotacion>(`${this.base}/anotaciones`, nueva);
  }

  // P06: dashboard de la fuente IoT. El cliente solo consulta; la ingesta entra por MQTT o por POST con clave de dispositivo.
  estadoTelemetria(): Observable<EstadoTelemetria> {
    return this.http.get<EstadoTelemetria>(`${this.base}/telemetria/estado`);
  }

  dispositivos(): Observable<Dispositivo[]> {
    return this.http.get<Dispositivo[]>(`${this.base}/telemetria/dispositivos`);
  }

  eventos(filtros: { dispositivo?: string; estado?: string; pagina?: number; tamano?: number }): Observable<PaginaEventos> {
    return this.http.get<PaginaEventos>(`${this.base}/telemetria/eventos`, { params: this.parametros(filtros) });
  }

  serie(sensorId: number, minutos: number, limite = 120): Observable<PuntoSerie[]> {
    const desde = new Date(Date.now() - minutos * 60000).toISOString();
    return this.http.get<PuntoSerie[]>(`${this.base}/telemetria/serie`, { params: this.parametros({ sensorId, desde, limite }) });
  }

  /** Solo viajan los filtros con valor; "Todas" en los selects es cadena vacia y no se envia. */
  private parametros(filtros: Record<string, unknown>): HttpParams {
    let params = new HttpParams();
    Object.entries(filtros).forEach(([clave, valor]) => {
      if (valor !== undefined && valor !== null && valor !== '') {
        params = params.set(clave, String(valor));
      }
    });
    return params;
  }

  /** Convierte cualquier fallo HTTP en el esquema Error del contrato para mostrarlo igual en todas las vistas. */
  static comoError(e: unknown): ErrorApi {
    if (e instanceof HttpErrorResponse) {
      if (e.error && typeof e.error === 'object' && 'mensaje' in e.error) {
        return e.error as ErrorApi;
      }
      if (e.status === 0) {
        return { codigo: 'SIN_CONEXION', mensaje: 'No hay conexion con la API. Verifica que el backend este en marcha.' };
      }
      return { codigo: 'HTTP_' + e.status, mensaje: 'La API respondio ' + e.status + '.' };
    }
    return { codigo: 'DESCONOCIDO', mensaje: 'Ocurrio un error inesperado.' };
  }
}
