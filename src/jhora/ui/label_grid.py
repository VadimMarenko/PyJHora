#!/usr/bin/env python
# -*- coding: UTF-8 -*-
# Copyright (C) Open Astro Technologies, USA.
# Modified by Sundar Sundaresan, USA. carnaticmusicguru2015@comcast.net
# Downloaded from https://github.com/naturalstupid/PyJHora

# This file is part of the "PyJHora" Python library
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.
from PyQt6.QtGui import QPixmap, QFont, QPainter
from PyQt6.QtWidgets import QWidget, QGridLayout, QApplication, QLabel

class LabelGrid(QWidget):

    def __init__(
        self,
        rows=2,
        columns=2,
        has_header=True,
        has_index=True,
        show_as_grid=True,
        data=None,
        colors=None,
        styles=None,
        label_font_size=10,
        fit_to_contents=True,
        set_labels_bold=True
    ):
        QWidget.__init__(self)

        if data is not None and len(data) > 0:
            rows = len(data)
            columns = len(data[0])
        else:
            data = [
                ['' for _ in range(columns)]
                for _ in range(rows)
            ]

        self._colors = colors
        self._styles = styles
        self._set_labels_bold = set_labels_bold
        self._fit_to_contents = fit_to_contents
        self._label_font_size = label_font_size
        self._rows = rows
        self._columns = columns
        self._has_header = has_header
        self._has_index = has_index

        self.labels = [
            [
                QLabel(data[r][c])
                for c in range(columns)
            ]
            for r in range(rows)
        ]

        self._label_style = (
            'font-size: ' +
            str(self._label_font_size) +
            'pt; '
        )

        if self._set_labels_bold:
            self._label_style += 'font-weight:bold; '

        self._header_style = 'font-weight:bold; '
        self._border_style = 'border: 1px solid black; '

        self._build_cell_styles()

        for r in range(self._rows):
            for c in range(self._columns):
                self.labels[r][c].setStyleSheet(
                    self._label_style +
                    self._border_style +
                    self._cell_styles[r][c]
                )

        # First column = row headers
        for r in range(self._rows):
            self.labels[r][0].setStyleSheet(
                self._label_style +
                self._header_style +
                self._border_style +
                self._cell_styles[r][0]
            )

        # First row = column headers
        for c in range(self._columns):
            self.labels[0][c].setStyleSheet(
                self._label_style +
                self._header_style +
                self._border_style +
                self._cell_styles[0][c]
            )

        self._grid_layout = QGridLayout()
        self.setLayout(self._grid_layout)

        for r in range(rows):
            for c in range(columns):
                self._grid_layout.addWidget(
                    self.labels[r][c],
                    r,
                    c
                )

        self._grid_layout.setSpacing(0)

        if self._fit_to_contents:
            self._grid_layout.setSizeConstraint(
                QGridLayout.SizeConstraint.SetMinimumSize
            )
            self.setMinimumSize(
                self._grid_layout.sizeHint()
            )

    def _build_cell_styles(self):

        # Default: black
        self._cell_styles = [
            [
                'color:black; '
                for _ in range(self._columns)
            ]
            for _ in range(self._rows)
        ]

        # Existing colors= support
        if (
            self._colors is not None
            and len(self._colors) == self._rows
            and len(self._colors[0]) == self._columns
        ):
            self._cell_styles = [
                [
                    'color:' +
                    self._colors[r][c] +
                    '; '
                    for c in range(self._columns)
                ]
                for r in range(self._rows)
            ]

        # New styles= support.
        # Each cell = (color, bold, italic).
        # styles takes priority over colors.
        if (
            self._styles is not None
            and len(self._styles) == self._rows
            and len(self._styles[0]) == self._columns
        ):

            self._cell_styles = []

            for r in range(self._rows):

                row_styles = []

                for c in range(self._columns):

                    color, bold, italic = (
                        self._styles[r][c]
                    )

                    style = (
                        'color:' +
                        str(color) +
                        '; '
                    )

                    if bold:
                        style += (
                            'font-weight:bold; '
                        )

                    if italic:
                        style += (
                            'font-style:italic; '
                        )

                    row_styles.append(style)

                self._cell_styles.append(
                    row_styles
                )

    def setSize(
        self,
        rows=2,
        columns=2
    ):
        self._rows = rows
        self._columns = columns

        self.labels = [
            [
                QLabel('')
                for _ in range(columns)
            ]
            for _ in range(rows)
        ]

        self._build_cell_styles()

        for r in range(self._rows):
            for c in range(self._columns):

                self.labels[r][c].setStyleSheet(
                    self._border_style +
                    self._cell_styles[r][c]
                )

        for r in range(self._rows):

            self.labels[r][0].setStyleSheet(
                self._header_style +
                self._border_style +
                self._cell_styles[r][0]
            )

        for c in range(self._columns):

            self.labels[0][c].setStyleSheet(
                self._header_style +
                self._border_style +
                self._cell_styles[0][c]
            )

        self._grid_layout.setSpacing(0)

        if self._fit_to_contents:

            self._grid_layout.setSizeConstraint(
                QGridLayout.SizeConstraint.SetFixedSize
            )

            self.setFixedSize(
                self._grid_layout.sizeHint()
            )

    def setData(
        self,
        data=None,
        colors=None,
        styles=None
    ):

        if data is None:
            data = [
                [
                    ''
                    for _ in range(self._columns)
                ]
                for _ in range(self._rows)
            ]

        if colors is not None:
            self._colors = colors

        if styles is not None:
            self._styles = styles

        self._build_cell_styles()

        for r in range(self._rows):

            for c in range(self._columns):

                self.labels[r][c].setText(
                    data[r][c]
                )

                self._grid_layout.addWidget(
                    self.labels[r][c],
                    r,
                    c
                )

                self.labels[r][c].setStyleSheet(
                    self._label_style +
                    self._border_style +
                    self._cell_styles[r][c]
                )

        for r in range(self._rows):

            self.labels[r][0].setStyleSheet(
                self._label_style +
                self._header_style +
                self._border_style +
                self._cell_styles[r][0]
            )

        for c in range(self._columns):

            self.labels[0][c].setStyleSheet(
                self._label_style +
                self._header_style +
                self._border_style +
                self._cell_styles[0][c]
            )

        self._grid_layout.setSpacing(0)

        if self._fit_to_contents:

            self._grid_layout.setSizeConstraint(
                QGridLayout.SizeConstraint.SetFixedSize
            )

            self.setFixedSize(
                self._grid_layout.sizeHint()
            )

if __name__ == "__main__":
    import sys
    def except_hook(cls, exception, traceback):
        print('exception called')
        sys.__excepthook__(cls, exception, traceback)
    sys.excepthook = except_hook
    App = QApplication(sys.argv)
    data = [['('+str(r)+','+str(c)+')' for c in range(3)] for r in range(3)]
    label_grid = LabelGrid(data=data)
    label_grid.show()
    sys.exit(App.exec())
    
    