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

@Component({
  imports: [],
  selector: 'app-chessboard',
  styleUrl: './chessboard.css',
  templateUrl: './chessboard.html',
})
export class Chessboard implements AfterViewInit, OnDestroy {
  @Input() fen = '';
  @Output() fenChange = new EventEmitter<string>();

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

    try {
      // Promotion toujours en dame : pas de dialogue de choix pour ce POC.
      this.game.move({ from: event.squareFrom, to: event.squareTo, promotion: 'q' });
    } catch {
      return false;
    }

    this.fenChange.emit(this.game.fen());
    return true;
  }

  resetBoard(): void {
    this.game.reset();
    this.board.setPosition(this.game.fen());
    this.fenChange.emit(this.game.fen());
  }

  undoMove(): void {
    if (!this.game.undo()) {
      return;
    }

    this.board.setPosition(this.game.fen());
    this.fenChange.emit(this.game.fen());
  }
}
