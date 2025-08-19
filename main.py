"""
Boom Finder, a minesweeper clone
"""

import enum
import random
import typing as T

from collections import Counter

import arcade
from arcade import gui
from arcade import key
from arcade import clock

SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
SCREEN_TITLE = 'Boom Finder'

BUTTON_WIDTH = 20
BUTTON_HEIGHT = 20

BUTTON_NORMAL_STYLE = gui.widgets.buttons.UIFlatButtonStyle(
    font_size=12,
    font_name='arial',
    font_color=arcade.color.BLACK,
    bg=arcade.color.GRAY,
    border=arcade.color.WHITE,
    border_width=1,
)
BUTTON_HOVER_STYLE = gui.widgets.buttons.UIFlatButtonStyle(
    font_size=12,
    font_name='arial',
    font_color=arcade.color.BLACK,
    bg=arcade.color.DARK_GRAY,
    border=arcade.color.WHITE,
    border_width=1,
)
BUTTON_PRESS_STYLE = gui.widgets.buttons.UIFlatButtonStyle(
    font_size=12,
    font_name='arial',
    font_color=arcade.color.BLACK,
    bg=arcade.color.DARK_BLUE_GRAY,
    border=arcade.color.WHITE,
    border_width=1,
)
BUTTON_EXPOSED_STYLE = gui.widgets.buttons.UIFlatButtonStyle(
    font_size=12,
    font_name='arial',
    font_color=arcade.color.BLACK,
    bg=arcade.color.LIGHT_GRAY,
    border=arcade.color.WHITE,
    border_width=1,
)
BUTTON_BOOM_EXPOSED_STYLE = gui.widgets.buttons.UIFlatButtonStyle(
    font_size=12,
    font_name='arial',
    font_color=arcade.color.RED,
    bg=arcade.color.LIGHT_GRAY,
    border=arcade.color.WHITE,
    border_width=1,
)
BUTTON_FLAGGED_STYLE = gui.widgets.buttons.UIFlatButtonStyle(
    font_size=12,
    font_name='arial',
    font_color=arcade.color.BLUE,
    bg=arcade.color.GRAY,
    border=arcade.color.WHITE,
    border_width=1,
)

# TODO: test style for highlighting widget bounds.
#       For some reason this style hasn't been working...
DEBUG_WIDGET_STYLE = gui.widgets.buttons.UIFlatButtonStyle(
    # font_size=12,
    # font_name='arial',
    font_color=arcade.color.RED,
    bg=arcade.color.YELLOW,
    border=arcade.color.RED,
    border_width=5,
)


class GameState(enum.Enum):
    MAIN = 1
    # OPTIONS = X
    GAME = 2
    GAME_OVER = 3

class CellState(enum.Enum):
    HIDDEN = 1
    FLAGGED = 2
    QUESTIONED = 3
    BLANK = 4
    # TODO: another state for number flagged, for display purposes?
    BOOM = 5


class GameOverView(gui.UIView):
    def __init__(self, window: arcade.Window):
        super().__init__()

        self.setup(window)

    def setup(self, window: arcade.Window):
        width = SCREEN_WIDTH / 4
        height = SCREEN_HEIGHT / 4

        inner_horz_box = gui.UIBoxLayout(
            x=0,
            y=0,
            width=width,
            height=height,
            vertical=True,
            align={'x': 'center', 'y': 'center'},
            size_hint=(1, 0.6),
        )

        inner_horz_box.add(
            gui.UILabel(
                text='GAME OVER! You boomed',
                text_color=arcade.color.RED,
                font_size=25,
            )
        )

        # TODO: style buttons, was breaking with kwarg 'style={....}', not sure why...
        restart_button = gui.UIFlatButton(width=200, height=40, text='restart')
        quit_button = gui.UIFlatButton(width=200, height=40, text='quit')

        @restart_button.event('on_click')
        def on_click_restart_button(event):
            self.window.restart_game()

        @quit_button.event('on_click')
        def on_click_exit_button(event):
            arcade.exit()

        inner_horz_box.add(restart_button)
        inner_horz_box.add(quit_button)

        self.add_widget(inner_horz_box)


class MainMenuView(gui.UIView):
    def __init__(self, window: arcade.Window):
        super().__init__()

        self.setup(window)

    def setup(self, window: arcade.Window):
        inner_vertical_box = gui.UIBoxLayout(
            x=0,
            y=0,
            width=SCREEN_WIDTH // 4,
            height=SCREEN_HEIGHT // 4,
            vertical=True,
            align={'x': 'center', 'y': 'center'},
            size_hint=(1, 0.6),
        )

        inner_vertical_box.add(
            gui.UILabel(
                text='Boom Finder',
                text_color=arcade.color.RED,
                font_size=25,
            )
        )

        # TODO: style buttons, was breaking with kwarg 'style={....}', not sure why...
        start_button = gui.UIFlatButton(width=200, height=40, text='start')
        quit_button = gui.UIFlatButton(width=200, height=40, text='quit')

        @start_button.event('on_click')
        def on_click_start_button(event):
            self.window.start_game()

        @quit_button.event('on_click')
        def on_click_exit_button(event):
            arcade.exit()

        inner_vertical_box.add(start_button)
        inner_vertical_box.add(quit_button)

        self.add_widget(inner_vertical_box)

    def on_key_release(self, key, _):
        # TODO: might or might not need this one... only if we want to allow for quit or menu, might just use buttons

        # TODO just for debugging during development
        if key == arcade.key.Q:
            print('you pressed q, quitting the game!')
            self.window.close()


class BoomButton(gui.UIFlatButton):
    """A boom cell on the UI boom grid."""

    def __init__(self, *args, **kwargs):
        self._grid_x = kwargs['grid_x']
        self._grid_y = kwargs['grid_y']
        self._surrounding_booms = kwargs.get('surrounding_booms', 0)
        self._is_boom = kwargs.get('is_boom', False)
        self._state = kwargs.get('boom_state', CellState.HIDDEN)

        disabled_style = BUTTON_EXPOSED_STYLE
        if self._is_boom:
            disabled_style = BUTTON_BOOM_EXPOSED_STYLE

        kwargs['style'] = {
            'normal': BUTTON_NORMAL_STYLE,
            'hover': BUTTON_HOVER_STYLE,
            'press': BUTTON_PRESS_STYLE,
            'disabled': disabled_style,
        }

        super().__init__(*args, **kwargs)

    def _get_window(self):
        """Returns the parent Window object.

        Right now this is hard coded bc we know where the window is in the layout hierarchy.
        But it would be better to pass a handle in on init... maybe
        """
        return self.parent.parent.parent.window

    def _get_boom_grid(self):
        """Returns the parent BoomGrid object.

        Right now this is hard coded bc we know where the boom grid is in the layout hierarchy.
        But it would be better to pass a handle in on init... maybe
        """
        return self.parent

    def _get_game_view(self):
        return self._get_window().current_view

    # TODO: house logic in parent grid
    # TODO: cache or passing boom_grid
    def _get_button_from(self, row, col):
        index = self._children_index_from(row, col)
        return self._get_boom_grid().children[index]

    # TODO: house logic in parent grid
    def _children_index_from(self, row, col):
        return (row * self._get_boom_grid().column_count) + col

    # TODO: house logic in parent grid
    def _is_outside_of_radius(self, current: T.Tuple[int, int], origin: T.Tuple[int, int], radius: int):
        x_dist = abs(origin[0] - current[0])
        y_dist = abs(origin[1] - current[1])
        hypot_squared = (x_dist ** 2) + (y_dist ** 2)

        return hypot_squared > (radius ** 2)

    def _is_within_radius(self, current: T.Tuple[int, int], origin: T.Tuple[int, int], radius: int):
        return not self._is_outside_of_radius(current, origin, radius)

    # TODO: house logic in parent grid
    def _is_within_grid(self, current: T.Tuple[int, int]):
        col, row = current
        boom_grid = self._get_boom_grid()

        return (
            row >= 0 and
            row < boom_grid.row_count and
            col >= 0 and
            col < boom_grid.column_count
        )

    # TODO: house logic in parent grid
    def expose_radius(self, origin: T.Tuple[int, int], radius=3):
        window = self._get_window()
        boom_grid = self._get_boom_grid()

        origin_x, origin_y = origin
        start_x = max(origin_x - radius, 0)
        start_y = max(origin_y - radius, 0)
        end_x = min(origin_x + radius, boom_grid.column_count)
        end_y = min(origin_y + radius, boom_grid.row_count)

        for row in range(start_y, end_y + 1):
            for col in range(start_x, end_x + 1):
                button = self._get_button_from(row, col)

                if button._is_outside_of_radius((col, row), origin, radius):
                    continue
                elif button._is_boom:
                    continue
                else:
                    text = button._surrounding_booms if button._surrounding_booms > 0 else ''
                    button.text = text
                    button.disabled = True
                    button._state = CellState.BLANK

    # def expose_radius(self, origin: T.Tuple[int, int], radius=3):
    #     window = self._get_window()
    #     visited = set()

    #     # TODO: rewrite to be iterative, not recursive.
    #     # TODO: current var should be button, current_pos is x, y tuple
    #     def _expose_button_recurse(current: T.Tuple[int, int], origin: T.Tuple[int, int], radius: int):
    #         if not self._is_within_grid(current):
    #             return  # base case: fell off edge of grid

    #         col, row = current
    #         button = self._get_button_from(row, col)
    #         # print(f'at {current} there are {button._surrounding_booms} booms')

    #         if current in visited:
    #             return  # base case: already visited
    #         elif button._is_outside_of_radius(current, origin, radius):
    #             return  # base case: outside of radius
    #         elif button._is_boom:
    #             pass
    #         elif button._surrounding_booms > 0:
    #             visited.add(current)

    #             # expose
    #             # col, row = current
    #             # button = self._get_button_from(row, col)
    #             button.disabled = True
    #             button._state = CellState.BLANK
    #             button.text = button._surrounding_booms

    #             return  # base case: hit adjacent to booms
    #         else:
    #             visited.add(current)

    #             # expose
    #             # col, row = current
    #             # button = self._get_button_from(row, col)
    #             button.disabled = True
    #             button._state = CellState.BLANK
    #             # button.text = ''

    #             # recurse 4 dirs: up, right, down, left
    #             x, y = current
    #             _expose_button_recurse((x, y - 1), origin, radius)
    #             _expose_button_recurse((x + 1, y), origin, radius)
    #             _expose_button_recurse((x, y + 1), origin, radius)
    #             _expose_button_recurse((x - 1, y), origin, radius)

    #     curr = (self._grid_x, self._grid_y)
    #     return _expose_button_recurse(curr, origin, radius)

    def on_click(self, event):
        # check if game is already started, if not trigger game start
        game_view = self._get_game_view()
        if not game_view.is_game_started:
            game_view.trigger_start_game()

        # TODO: arcade not sending right click... not sure what to do
        if self._state == CellState.HIDDEN:
            # arcade isn't reporting a right-click, using shift+click for now
            if event.modifiers & key.MOD_SHIFT:
                # toggle from hidden -> flagged
                self._state = CellState.FLAGGED
                self.text = '@'
                self.style['normal'] = BUTTON_FLAGGED_STYLE

                # TODO if boom -> inform game of found boom, to keep track
            elif self._is_boom:
                # expose boom
                self.disabled = True
                self._state = CellState.BOOM
                self.text = 'b'

                self._get_window().end_game()
            else:
                # expose non-boom
                self.disabled = True
                self._state = CellState.BLANK

                if self._surrounding_booms > 0:
                    self.text = self._surrounding_booms
                else:
                    # give a little info for blank cells; expose a radius of buttons, but not booms
                    self.expose_radius((self._grid_x, self._grid_y))
        elif self._state == CellState.FLAGGED:
            if event.modifiers & key.MOD_SHIFT:
                self._state = CellState.HIDDEN
                self.text = ''
                self.style['normal'] = BUTTON_NORMAL_STYLE

        # TODO: check for end of game: flagged all booms

        super().on_click(event)


class BoomGridLayout(gui.widgets.layout.UIGridLayout):
    def __init__(
        self,
        x=0,
        y=0,
        width=1,
        height=1,
        size_hint=(1,1),
        column_count=1,
        row_count=1,
    ):
        super().__init__(
            x=x,
            y=y,
            width=width,
            height=height,
            size_hint=size_hint,
            column_count=column_count,
            row_count=row_count,
        )

        self.boom_count = 30
        self.grid_width = 30
        self.grid_height = 30

        self.setup()

    def setup(self):
        boom_coords = self._generate_boom_coords()
        self._setup_grid_buttons(boom_coords)
        self._mark_surrounding_booms(boom_coords)

    def _random_coords(self, width, height):
        # NOTE: both randint() bounds are inclusive
        return (
            random.randint(0, width - 1),
            random.randint(0, height - 1),
        )

    def _generate_boom_coords(self):
        coords = set()

        while len(coords) < self.boom_count:
            coords.add(self._random_coords(self.grid_width, self.grid_height))

        return coords

    def _setup_grid_buttons(self, boom_coords):
        # TODO: could build a 2d list grid and do marking there, then translate into UI elements.
        #
        # Run through grid bounds, setup buttons in GridLayout.
        for row in range(self.grid_height):
            for col in range(self.grid_width):
                is_boom = True if (col, row) in boom_coords else False

                button = BoomButton(
                    x=col * BUTTON_WIDTH,
                    y=row * BUTTON_HEIGHT,
                    width=BUTTON_WIDTH,
                    height=BUTTON_HEIGHT,
                    grid_x=col,
                    grid_y=row,
                    is_boom=is_boom,
                )
                self.add(button, column=col, row=row)

    def _mark_surrounding_booms(self, boom_coords):
        # mark _surroudning_booms for buttons that surround booms
        for x, y in boom_coords:
            btn = self._get_button(y, x)

            # increment surrounding cells boom counts, where not a boom
            for row in range(y-1, y+2):
                for col in range(x-1, x+2):
                    # skip anything outside of the grid, edge cases
                    if (
                        row < 0 or
                        col < 0 or
                        row >= self.grid_height or
                        col >= self.grid_width
                    ):
                        continue

                    # don't mark just created boom
                    if row == y and col == x:
                        continue

                    # don't increment surrounding boom cells
                    btn = self._get_button(row, col)
                    if not btn._is_boom:
                        btn._surrounding_booms += 1

    def _get_button(self, row, col):
        index = self._children_index(row, col)
        return self.children[index]

    def _children_index(self, row, col):
        return (row * self.column_count) + col


class GameView(gui.UIView):
    def __init__(self, window: arcade.Window):
        super().__init__()

        self.boom_count = 30
        self.grid_width = 30
        self.grid_height = 30
        self.boom_grid = None

        self.start_time = None
        self.is_game_started = False

        self._setup_timer_label()
        self._setup_boom_grid()

    def trigger_start_game(self):
        self.is_game_started = True
        self.start_time = clock.GLOBAL_CLOCK.time

    def on_update(self, delta_time):
        # TODO: noticed slight lagginess after adding timer, check it out
        if self.is_game_started:
            elapsed = int(clock.GLOBAL_CLOCK.time_since(self.start_time))
            self.timer_label.text = elapsed

        super().on_update(delta_time)

    def _setup_timer_label(self):
        self.timer_label = gui.UILabel(
            text='0',
            # x=WINDOW_WIDTH // 2,
            x=self.window.width - 200,
            # y=WINDOW_HEIGHT - 50,
            y=self.window.height - 50,
            # TODO: set background color so it looks distinct from background, maybe inset?
            # color=arcade.color.WHITE,
            font_size=30,
            anchor_x='left',
        )
        self.add_widget(self.timer_label)

    def _setup_boom_grid(self):
        # TODO: create BoomGrid object that houses all logic for setting up booms and delegating actions to booms
        self.boom_grid = BoomGridLayout(
            x=0,
            y=0,
            width=self.grid_width * BUTTON_WIDTH,
            height=self.grid_height * BUTTON_HEIGHT,
            size_hint=(1, 1),
            column_count=self.grid_width,
            row_count=self.grid_height,
        )

        # move rendering logic elsewhere? right now kind of intertwined
        anchor = gui.UIAnchorLayout(
            x=0,
            y=0,
            width=self.width - 50,
            height=self.height - 50,
            vertical=False,
            align={'x': 'center', 'y': 'center'},
            size_hint=(1, 1),
            style=DEBUG_WIDGET_STYLE,
        )
        anchor.add(self.boom_grid)
        self.add_widget(anchor)

    # TODO: need to use this on a parent View object to implement right-click functionality... kinda weird...
    # def on_mouse_press(self, x, y, button, modifiers):
    #     import pdb; pdb.set_trace()
    #     if button == arcade.MOUSE_BUTTON_RIGHT:
    #         self._right_mouse_clicked = True

    #     super().on_mouse_press(x, y, button, modifiers)

    def on_key_release(self, key, _):
        # TODO: might or might not need this one... only if we want to allow for quit or menu, might just use buttons
        pass

        # TODO just for debugging during development
        if key == arcade.key.Q:
            print('you pressed q, quitting the game!')
            self.window.close()


class BoomFinder(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE, resizable=False)

        self.current_game_state = GameState.MAIN
        self.current_game_view = MainMenuView(self)

    def setup(self):
        # Set the initial view
        self.show_view(self.current_game_view)

    def start_game(self):
        """Start game from main menu."""
        self.current_game_state = GameState.GAME
        self.current_game_view = GameView(self)
        self.show_view(self.current_game_view)

    def restart_game(self):
        """Restart game after a game over."""
        # TODO: if not special logic emerges, just call start_game directly and remove this.
        self.start_game()

    def end_game(self):
        """Ends game when a boom is exposed."""
        self.current_game_state = GameState.GAME_OVER
        self.current_game_view = GameOverView(self)
        self.show_view(self.current_game_view)


def main():
    window = BoomFinder()
    window.setup()
    arcade.run()


if __name__ == '__main__':
    main()
