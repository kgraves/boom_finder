import enum
import random
import typing as T

from dataclasses import dataclass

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


class GameState(enum.Enum):
    MAIN = 1
    # OPTIONS = X
    GAME = 2
    GAME_OVER = 3
    WIN = 4

class CellState(enum.Enum):
    HIDDEN = 1
    FLAGGED = 2
    QUESTIONED = 3  # TODO: not currently used, delete?
    BLANK = 4
    BOOM = 5


class StyledLabel(gui.UIStyledWidget, gui.UILabel):
    @dataclass
    class UIStyle(gui.UIStyleBase):
        pass

    DEFAULT_STYLE = {
        "normal": UIStyle(),
        "hover": UIStyle(),
        "press": UIStyle(),
        "disabled": UIStyle()
    }

    def get_current_state(self):
        if self.disabled:
            return "disabled"
        elif self.pressed:
            return "press"
        elif self.hovered:
            return "hover"
        else:
            return "normal"


# TODO: The whole reaosn for creating this is to be able to style labels, but it's not working...
#       Even following what they suggest in their docs.
#       https://api.arcade.academy/en/stable/programming_guide/gui/style.html#advanced
class ClockStyledLabel(StyledLabel):
    @dataclass
    class ClockUIStyle(gui.UIStyleBase):
        color: T.Any = arcade.color.PINK
        bg: T.Any = arcade.color.PINK
        border: T.Any = arcade.color.DARK_RED
        border_width: T.Any = 5

    DEFAULT_STYLE = {
        "normal": ClockUIStyle(
            color=arcade.color.PINK,
            bg=arcade.color.PINK,
            border=arcade.color.DARK_RED,
            border_width=5,
        ),
        "hover": ClockUIStyle(
            color=arcade.color.PINK,
            bg=arcade.color.PINK,
            border=arcade.color.DARK_RED,
            border_width=5,
        ),
        "press": ClockUIStyle(
            color=arcade.color.PINK,
            bg=arcade.color.PINK,
            border=arcade.color.DARK_RED,
            border_width=5,
        ),
        "disabled": ClockUIStyle(
            color=arcade.color.PINK,
            bg=arcade.color.PINK,
            border=arcade.color.DARK_RED,
            border_width=5,
        )
    }

    # DEFAULT_STYLE = {
    #     "normal": UIStyle(),
    #     "hover": UIStyle(),
    #     "press": UIStyle(),
    #     "disabled": UIStyle()
    # }

    # def get_current_state(self):
    #     if self.disabled:
    #         return "disabled"
    #     elif self.pressed:
    #         return "press"
    #     elif self.hovered:
    #         return "hover"
    #     else:
    #         return "normal"




class GameWinView(gui.UIView):
    def __init__(self, window: arcade.Window):
        super().__init__()

        self.setup(window)

    def setup(self, window: arcade.Window):
        width = SCREEN_WIDTH // 4
        height = SCREEN_HEIGHT // 4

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
                text='Woo hoo! you didn\'t boom',
                text_color=arcade.color.RED,
                font_size=25,
            )
        )

        # TODO: style buttons, was breaking with kwarg 'style={....}', not sure why...
        new_game_button = gui.UIFlatButton(width=200, height=40, text='new game')
        quit_button = gui.UIFlatButton(width=200, height=40, text='quit')

        @new_game_button.event('on_click')
        def on_click_new_game_button(event):
            self.window.start_game()

        @quit_button.event('on_click')
        def on_click_exit_button(event):
            arcade.exit()

        inner_horz_box.add(new_game_button)
        inner_horz_box.add(quit_button)

        self.add_widget(inner_horz_box)


class GameOverView(gui.UIView):
    def __init__(self, window: arcade.Window):
        super().__init__()

        self.setup(window)

    def setup(self, window: arcade.Window):
        width = SCREEN_WIDTH // 4
        height = SCREEN_HEIGHT // 4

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

    # TODO just for debugging during development
    def on_key_release(self, key, _):
        if key == arcade.key.Q:
            print('you pressed q, quitting the game!')
            self.window.close()


class BoomButton(gui.UIFlatButton):
    """A boom cell on the UI boom grid."""

    def __init__(self, *args, **kwargs):
        self.grid_x = kwargs['grid_x']
        self.grid_y = kwargs['grid_y']
        self.surrounding_booms = kwargs.get('surrounding_booms', 0)
        self.is_boom = kwargs.get('is_boom', False)
        self.state = kwargs.get('boom_state', CellState.HIDDEN)

        disabled_style = BUTTON_EXPOSED_STYLE
        if self.is_boom:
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

    def set_flagged_style(self):
        self.state = CellState.FLAGGED
        self.text = '@'
        self.style['normal'] = BUTTON_FLAGGED_STYLE

    def set_boom_exposed_style(self):
        self.disabled = True
        self.state = CellState.BOOM
        self.text = 'b'

    def set_non_boom_exposed_style(self):
        self.disabled = True
        self.state = CellState.BLANK

        if self.surrounding_booms > 0:
            self.text = self.surrounding_booms

    def set_hidden_style(self):
        self.state = CellState.HIDDEN
        self.text = ''
        self.style['normal'] = BUTTON_NORMAL_STYLE

    def on_click(self, event):
        game_view = self._get_game_view()
        if not game_view.is_game_started:
            game_view.trigger_start_game()

        if self.state == CellState.HIDDEN:
            # arcade isn't reporting a right-click, using shift+click for now
            if event.modifiers & key.MOD_SHIFT:
                self.set_flagged_style()
                self._get_boom_grid().handle_flagged((self.grid_x, self.grid_y), self.is_boom)
            elif self.is_boom:
                self.set_boom_exposed_style()
                self._get_window().end_game()
            else:
                self.set_non_boom_exposed_style()

                if self.surrounding_booms <= 0:
                    self._get_boom_grid().handle_grid_button_click((self.grid_x, self.grid_y))
        elif self.state == CellState.FLAGGED:
            if event.modifiers & key.MOD_SHIFT:
                self.set_hidden_style()
                self._get_boom_grid().handle_unflagged((self.grid_x, self.grid_y), self.is_boom)

        super().on_click(event)


# TODO: separate presentation vs game logic into separate classes.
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
        self.flagged_booms = 0
        self.correctly_flagged_booms = 0
        self.grid_width = 30
        self.grid_height = 30

        self.setup()

    def setup(self):
        self._boom_coords = self._generate_boom_coords()
        self._setup_grid_buttons(self._boom_coords)
        self._mark_surrounding_booms(self._boom_coords)

    def _get_window(self):
        return arcade.get_window()

    def _get_game_view(self):
        return self._get_window().current_view

    def _get_button_from(self, row, col):
        index = self._children_index_from(row, col)
        return self.children[index]

    def _children_index_from(self, row, col):
        return (row * self.column_count) + col

    def _is_outside_of_radius(self, current: T.Tuple[int, int], origin: T.Tuple[int, int], radius: int):
        x_dist = abs(origin[0] - current[0])
        y_dist = abs(origin[1] - current[1])
        hypot_squared = (x_dist ** 2) + (y_dist ** 2)

        return hypot_squared > (radius ** 2)

    def _is_within_radius(self, current: T.Tuple[int, int], origin: T.Tuple[int, int], radius: int):
        return not self._is_outside_of_radius(current, origin, radius)

    def _is_within_grid(self, current: T.Tuple[int, int]):
        col, row = current

        return (
            row >= 0 and
            row < self.row_count and
            col >= 0 and
            col < self.column_count
        )

    def handle_grid_button_click(self, pos):
        self.expose_radius(pos)

    def handle_flagged(self, pos, is_boom):
        if is_boom:
            self.correctly_flagged_booms += 1

        self.flagged_booms += 1
        self._get_game_view().update_flagged(self.flagged_booms)

        if self.correctly_flagged_booms == self.boom_count:
            self._get_window().win_game()

    def handle_unflagged(self, pos, is_boom):
        if is_boom:
            self.correctly_flagged_booms -= 1

        self.flagged_booms -= 1
        self._get_game_view().update_flagged(self.flagged_booms)

    def expose_radius(self, origin: T.Tuple[int, int], radius=3):
        window = self._get_window()

        origin_x, origin_y = origin
        start_x = max(origin_x - radius, 0)
        start_y = max(origin_y - radius, 0)
        end_x = min(origin_x + radius, self.column_count)
        end_y = min(origin_y + radius, self.row_count)

        for row in range(start_y, end_y + 1):
            for col in range(start_x, end_x + 1):
                if not self._is_within_grid((col, row)):
                    continue

                button = self._get_button_from(row, col)

                if self._is_outside_of_radius((col, row), origin, radius):
                    continue
                elif button.is_boom:
                    continue
                else:
                    button.set_non_boom_exposed_style()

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
        for x, y in boom_coords:
            btn = self._get_button(y, x)

            for row in range(y-1, y+2):
                for col in range(x-1, x+2):
                    if not self._is_within_grid((col, row)):
                        continue

                    if row == y and col == x:
                        continue

                    btn = self._get_button(row, col)
                    if not btn.is_boom:
                        btn.surrounding_booms += 1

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
        self._setup_flagged_label()
        self._setup_boom_grid()

    def trigger_start_game(self):
        self.is_game_started = True
        self.start_time = int(clock.GLOBAL_CLOCK.time)
        self._last_time = self.start_time

    def on_update(self, delta_time):
        super().on_update(delta_time)

        if self.is_game_started:
            current_game_time = int(clock.GLOBAL_CLOCK.time) - self.start_time
            last_time = self._last_time - self.start_time

            # NOTE: updating the UI on every on_update call creates major laginess. Only update when needed.
            if last_time < current_game_time:
                self.timer_label.text = current_game_time
                self._last_time = current_game_time

    def update_flagged(self, number):
        self.flagged_label.text = number

    def _setup_timer_label(self):
        self.timer_label = ClockStyledLabel(
            text='0',
            x=self.window.width - 200,
            y=self.window.height - 50,
            text_color=arcade.color.RED,
            font_size=30,
            anchor_x='left',
            style=ClockStyledLabel.DEFAULT_STYLE,
        )
        self.add_widget(self.timer_label)

    def _setup_flagged_label(self):
        self.flagged_label = ClockStyledLabel(
            text='0',
            x=self.window.width - 200,
            y=self.window.height - 100,
            text_color=arcade.color.BLUE,
            font_size=30,
            anchor_x='left',
            style=ClockStyledLabel.DEFAULT_STYLE,
        )
        self.add_widget(self.flagged_label)

    def _setup_boom_grid(self):
        self.boom_grid = BoomGridLayout(
            x=0,
            y=0,
            width=self.grid_width * BUTTON_WIDTH,
            height=self.grid_height * BUTTON_HEIGHT,
            size_hint=(1, 1),
            column_count=self.grid_width,
            row_count=self.grid_height,
        )

        anchor = gui.UIAnchorLayout(
            x=0,
            y=0,
            width=self.width - 50,
            height=self.height - 50,
            vertical=False,
            align={'x': 'center', 'y': 'center'},
            size_hint=(1, 1),
        )
        anchor.add(self.boom_grid)
        self.add_widget(anchor)

    def on_key_release(self, key, _):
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

    def win_game(self):
        """End game with a win."""
        self.current_game_state = GameState.WIN
        self.current_game_view = GameWinView(self)
        self.show_view(self.current_game_view)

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
