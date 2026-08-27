import { Component, inject, signal } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { Chessboard } from './chessboard/chessboard';
import { Recommendations } from './recommendations/recommendations';
import { Agent, AnalyzeResponse } from './agent';

@Component({
  imports: [RouterOutlet, Chessboard, Recommendations],
  selector: 'app-root',
  styleUrl: './app.css',
  templateUrl: './app.html',
})
export class App {
  private agent = inject(Agent);

  protected readonly title = signal('frontend');
  protected readonly fen = signal('');
  protected readonly loading = signal(false);
  protected readonly error = signal<string | null>(null);
  protected readonly analysis = signal<AnalyzeResponse | null>(null);

  onFenChange(fen: string): void {
    this.fen.set(fen);
    this.loading.set(true);
    this.error.set(null);

    this.agent.analyze(fen).subscribe({
      next: (response) => {
        this.analysis.set(response);
        this.loading.set(false);
      },
      error: () => {
        this.error.set("Impossible de contacter l'agent, réessaie dans un instant.");
        this.loading.set(false);
      },
    });
  }
}
