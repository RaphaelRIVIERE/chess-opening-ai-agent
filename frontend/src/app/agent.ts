import { HttpClient } from '@angular/common/http';
import { Service, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { environment } from '../environments/environment';

export interface Opening {
  eco: string;
  name: string;
}

export interface Player {
  name: string;
  rating: number;
}

export interface Game {
  id: string;
  winner: string | null;
  white: Player;
  black: Player;
  year: number;
  month: string | null;
}

export interface Move {
  uci: string;
  san: string;
  averageRating: number;
  white: number;
  draws: number;
  black: number;
  game: Game | null;
  opening: Opening | null;
}

export interface MovesResponse {
  white: number;
  draws: number;
  black: number;
  moves: Move[];
  topGames: Game[];
  opening: Opening | null;
}

export interface EvaluationResponse {
  type: string;
  value: number;
}

export interface Chunk {
  text: string;
  opening_name: string;
}

export interface VectorSearchResponse {
  query: string;
  results: Chunk[];
}

export interface VideoOut {
  video_id: string;
  title: string;
  channel: string;
  url: string;
  thumbnail_url: string | null;
}

export interface VideosResponse {
  opening: string;
  videos: VideoOut[];
}

export interface AnalyzeResponse {
  fen: string;
  source: string;
  moves: MovesResponse | null;
  evaluation: EvaluationResponse | null;
  opening_name: string | null;
  context: VectorSearchResponse | null;
  videos: VideosResponse | null;
  warnings: string[];
}

@Service()
export class Agent {
  private http = inject(HttpClient);

  analyze(fen: string): Observable<AnalyzeResponse> {
    return this.http.get<AnalyzeResponse>(`${environment.apiBaseUrl}/analyze`, {
      params: { fen },
    });
  }
}
