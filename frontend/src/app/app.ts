import { Component, ViewChild, inject, signal } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { BoardChange, Chessboard } from './chessboard/chessboard';
import { HistoryPanel } from './history-panel/history-panel';
import { MoveList, MoveListItem } from './move-list/move-list';
import { Recommendations } from './recommendations/recommendations';
import { Agent, AnalyzeResponse } from './agent';
import { History, TrackedOpening } from './history';

// FEN de la position de départ, utilisée quand on démarre un suivi avant tout coup joué.
const STARTING_FEN = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1';

@Component({
  imports: [RouterOutlet, Chessboard, Recommendations, HistoryPanel, MoveList],
  selector: 'app-root',
  styleUrl: './app.css',
  templateUrl: './app.html',
})
export class App {
  private agent = inject(Agent);
  private history = inject(History);

  @ViewChild(Chessboard) private chessboardRef?: Chessboard;

  protected readonly title = signal('frontend');
  protected readonly fen = signal('');
  protected readonly loading = signal(false);
  protected readonly error = signal<string | null>(null);
  protected readonly analysis = signal<AnalyzeResponse | null>(null);
  protected readonly trackedOpeningId = signal<string | null>(null);
  protected readonly historyError = signal<string | null>(null);
  protected readonly moveList = signal<MoveListItem[]>([]);

  onFenChange(change: BoardChange): void {
    this.fen.set(change.fen);
    this.loading.set(true);
    this.error.set(null);

    this.agent.analyze(change.fen).subscribe({
      next: (response) => {
        this.analysis.set(response);
        this.loading.set(false);

        const openingId = this.trackedOpeningId();
        if (openingId && change.reason === 'move' && change.san) {
          this.history.recordStep(openingId, change.fen, change.san, response).subscribe({
            error: () => {
              this.historyError.set("Impossible d'enregistrer ce coup dans l'historique.");
            },
          });
        }
      },
      error: () => {
        this.error.set("Impossible de contacter l'agent, réessaie dans un instant.");
        this.loading.set(false);
      },
    });

    switch (change.reason) {
      case 'move':
        this.moveList.update((items) => [...items, { fen: change.fen, san: change.san! }]);
        break;
      case 'reset':
        // Réinitialiser l'échiquier et arrête le suivi en cours
        this.moveList.set([]);
        this.trackedOpeningId.set(null);
        this.historyError.set(null);
        break;
      case 'undo':
        this.moveList.update((items) => items.slice(0, -1));
        break;
      case 'load':
        // Navigation dans une séquence déjà affichée : la liste ne change pas.
        break;
    }
  }

  onLoadFen(fen: string): void {
    this.chessboardRef?.loadFen(fen);
  }

  onOpeningSelected(tracked: TrackedOpening): void {
    this.moveList.set(tracked.steps.map((step) => ({ fen: step.fen, san: step.move_san })));
    // Reprendre une ouverture déjà suivie met à jour ce même suivi
    this.trackedOpeningId.set(tracked.id);
  }

  startTracking(): void {
    this.historyError.set(null);
    this.history.createTrackedOpening(this.fen() || STARTING_FEN).subscribe({
      next: (tracked) => {
        this.trackedOpeningId.set(tracked.id);
      },
      error: () => {
        this.historyError.set('Impossible de démarrer le suivi de cette ouverture.');
      },
    });
  }
}
