import { HttpClient } from '@angular/common/http';
import { Service, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { environment } from '../environments/environment';
import { AnalyzeResponse, VectorSearchResponse, VideosResponse } from './agent';

export interface OpeningStep {
  fen: string;
  move_san: string;
  source: string;
  opening_name: string | null;
  context: VectorSearchResponse | null;
  videos: VideosResponse | null;
  recorded_at: string;
}

export interface TrackedOpening {
  id: string;
  name: string;
  starting_fen: string;
  steps: OpeningStep[];
  created_at: string;
  updated_at: string;
}

export interface TrackedOpeningSummary {
  id: string;
  name: string;
  starting_fen: string;
  steps_count: number;
  created_at: string;
  updated_at: string;
}

@Service()
export class History {
  private http = inject(HttpClient);

  createTrackedOpening(startingFen: string, name?: string): Observable<TrackedOpening> {
    return this.http.post<TrackedOpening>(`${environment.apiBaseUrl}/history`, {
      starting_fen: startingFen,
      name: name ?? null,
    });
  }

  listTrackedOpenings(): Observable<TrackedOpeningSummary[]> {
    return this.http.get<TrackedOpeningSummary[]>(`${environment.apiBaseUrl}/history`);
  }

  getTrackedOpening(id: string): Observable<TrackedOpening> {
    return this.http.get<TrackedOpening>(`${environment.apiBaseUrl}/history/${id}`);
  }

  deleteTrackedOpening(id: string): Observable<void> {
    return this.http.delete<void>(`${environment.apiBaseUrl}/history/${id}`);
  }

  // Le coup joué (SAN) vient du composant échiquier ; le reste (source,
  // contexte, vidéos) vient de l'analyse déjà effectuée pour cette position,
  // réutilisée ici pour éviter un second appel à /analyze.
  recordStep(
    id: string,
    fen: string,
    moveSan: string,
    analysis: AnalyzeResponse,
  ): Observable<TrackedOpening> {
    return this.http.post<TrackedOpening>(`${environment.apiBaseUrl}/history/${id}/steps`, {
      fen,
      move_san: moveSan,
      source: analysis.source,
      opening_name: analysis.opening_name,
      context: analysis.context,
      videos: analysis.videos,
    });
  }
}
