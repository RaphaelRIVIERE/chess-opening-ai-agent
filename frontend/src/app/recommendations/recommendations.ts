import { Component, EventEmitter, Input, Output } from '@angular/core';
import { AnalyzeResponse } from '../agent';

@Component({
  imports: [],
  selector: 'app-recommendations',
  styleUrl: './recommendations.css',
  templateUrl: './recommendations.html',
})
export class Recommendations {
  @Input() analysis: AnalyzeResponse | null = null;
  @Input() loading = false;
  @Input() trackedOpeningId: string | null = null;
  @Output() trackOpening = new EventEmitter<void>();

  get evaluationLabel(): string | null {
    const evaluation = this.analysis?.evaluation;
    const fen = this.analysis?.fen;
    if (!evaluation || !fen) {
      return null;
    }

    const sideToMove = fen.split(' ')[1] === 'b' ? 'noirs' : 'blancs';
    const opponent = sideToMove === 'blancs' ? 'noirs' : 'blancs';

    if (evaluation.type === 'mate') {
      const movesToMate = Math.abs(evaluation.value);
      const favored = evaluation.value >= 0 ? sideToMove : opponent;
      return `Mat en ${movesToMate} pour les ${favored}`;
    }

    const pawns = Math.abs(evaluation.value) / 100;
    if (pawns < 0.1) {
      return 'Position équilibrée';
    }

    const favored = evaluation.value >= 0 ? sideToMove : opponent;
    const roundedPawns = Math.round(pawns * 10) / 10;
    const rounded = roundedPawns.toFixed(1).replace('.', ',');
    const unit = roundedPawns <= 1 ? 'pion' : 'pions';
    return `Avantage de ${rounded} ${unit} pour les ${favored}`;
  }
}
