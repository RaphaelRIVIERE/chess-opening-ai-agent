import {
  AfterViewInit,
  Component,
  ElementRef,
  EventEmitter,
  Input,
  OnDestroy,
  Output,
  ViewChild,
} from '@angular/core';
import { Chessboard as CmChessboard, INPUT_EVENT_TYPE } from 'cm-chessboard';
import { Chess } from 'chess.js';

export type BoardChangeReason = 'move' | 'reset' | 'undo' | 'load';

export interface BoardChange {
  fen: string;
  // Coup joué (SAN), renseigné uniquement quand reason vaut 'move'.
  san: string | null;
  reason: BoardChangeReason;
}

@Component({
  imports: [],
  selector: 'app-chessboard',
  styleUrl: './chessboard.css',
  templateUrl: './chessboard.html',
})
export class Chessboard implements AfterViewInit, OnDestroy {
  @Input() fen = '';
  @Output() fenChange = new EventEmitter<BoardChange>();

  @ViewChild('boardContainer', { static: true })
  private boardContainer!: ElementRef<HTMLElement>;

  private board?: any;
  private game = new Chess();

  ngAfterViewInit(): void {
    if (this.fen) {
      this.game.load(this.fen);
    }

    this.board = new CmChessboard(this.boardContainer.nativeElement, {
      position: this.game.fen(),
      assetsUrl: 'assets/cm-chessboard/',
    });

    this.board.enableMoveInput((event: any) => this.handleMoveInput(event));
  }

  ngOnDestroy(): void {
    this.board?.destroy();
  }

  private handleMoveInput(event: any): boolean {
    if (event.type !== INPUT_EVENT_TYPE.validateMoveInput) {
      return true;
    }

    let move;
    try {
      // Promotion toujours en dame : pas de dialogue de choix pour ce POC.
      move = this.game.move({ from: event.squareFrom, to: event.squareTo, promotion: 'q' });
    } catch {
      return false;
    }

    this.fenChange.emit({ fen: this.game.fen(), san: move.san, reason: 'move' });
    return true;
  }

  resetBoard(): void {
    this.game.reset();
    this.board.setPosition(this.game.fen());
    this.fenChange.emit({ fen: this.game.fen(), san: null, reason: 'reset' });
  }

  undoMove(): void {
    if (!this.game.undo()) {
      return;
    }

    this.board.setPosition(this.game.fen());
    this.fenChange.emit({ fen: this.game.fen(), san: null, reason: 'undo' });
  }

  loadFen(fen: string): void {
    this.game.load(fen);
    this.board.setPosition(this.game.fen());
    this.fenChange.emit({ fen: this.game.fen(), san: null, reason: 'load' });
  }

  // Recharge une partie en rejouant chaque coup, pour que l'historique interne
  // de chess.js existe vraiment (sinon "Coup précédent" n'a rien à annuler).
  loadMoves(sanMoves: string[]): void {
    this.game.reset();
    for (const san of sanMoves) {
      this.game.move(san);
    }

    this.board.setPosition(this.game.fen());
    this.fenChange.emit({ fen: this.game.fen(), san: null, reason: 'load' });
  }
}
