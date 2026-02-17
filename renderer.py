"""
Renderer Module
Handles all drawing operations using pygame.
Draws grid, axes, shapes, and UI elements.
"""

import pygame
import numpy as np
from shape import Shape
from transform import create_transformation_string


class Color:
    """Color constants for consistent styling."""
    BLACK = (0, 0, 0)
    WHITE = (255, 255, 255)
    GRAY = (128, 128, 128)
    DARK_GRAY = (64, 64, 64)
    LIGHT_GRAY = (200, 200, 200)
    RED = (255, 0, 0)
    GREEN = (0, 255, 0)
    BLUE = (0, 0, 255)
    CYAN = (0, 255, 255)
    MAGENTA = (255, 0, 255)
    YELLOW = (255, 255, 0)
    ORANGE = (255, 165, 0)


class Renderer:
    """Handles all rendering operations."""
    
    def __init__(self, screen: pygame.Surface, width: int, height: int):
        """
        Initialize renderer.
        
        Args:
            screen: pygame.Surface to draw on
            width: Screen width in pixels
            height: Screen height in pixels
        """
        self.screen = screen
        self.width = width
        self.height = height
        self.center_x = width // 2
        self.center_y = height // 2
        
        # Font for text rendering
        self.font_large = pygame.font.Font(None, 28)
        self.font_medium = pygame.font.Font(None, 24)
        self.font_small = pygame.font.Font(None, 20)
        
        # Grid parameters
        self.grid_spacing = 40  # pixels between grid lines
        self.grid_color = Color.DARK_GRAY
        self.axis_color = Color.ORANGE
        
    def clear(self):
        """Clear screen with background color."""
        self.screen.fill(Color.BLACK)
    
    def draw_grid(self):
        """Draw background coordinate grid."""
        # Vertical lines
        x = self.center_x % self.grid_spacing
        while x < self.width:
            pygame.draw.line(self.screen, self.grid_color, 
                           (x, 0), (x, self.height), 1)
            x += self.grid_spacing
        
        # Horizontal lines
        y = self.center_y % self.grid_spacing
        while y < self.height:
            pygame.draw.line(self.screen, self.grid_color,
                           (0, y), (self.width, y), 1)
            y += self.grid_spacing
    
    def draw_axes(self):
        """Draw X and Y axes through screen center."""
        # X-axis (horizontal)
        pygame.draw.line(self.screen, self.axis_color,
                        (0, self.center_y), (self.width, self.center_y), 2)
        
        # Y-axis (vertical)
        pygame.draw.line(self.screen, self.axis_color,
                        (self.center_x, 0), (self.center_x, self.height), 2)
        
        # Draw axis labels
        x_label = self.font_small.render("X", True, self.axis_color)
        y_label = self.font_small.render("Y", True, self.axis_color)
        
        self.screen.blit(x_label, (self.center_x + 10, self.center_y - 20))
        self.screen.blit(y_label, (self.center_x - 20, self.center_y - 10))
    
    def world_to_screen(self, x: float, y: float) -> tuple:
        """
        Convert world coordinates to screen coordinates.
        
        World coordinates: origin at screen center, Y-up
        Screen coordinates: origin at top-left, Y-down
        
        Args:
            x: World X coordinate
            y: World Y coordinate
            
        Returns:
            (screen_x, screen_y) tuple
        """
        screen_x = self.center_x + x
        screen_y = self.center_y - y  # Flip Y axis
        return int(screen_x), int(screen_y)
    
    def screen_to_world(self, screen_x: float, screen_y: float) -> tuple:
        """
        Convert screen coordinates to world coordinates.
        
        Args:
            screen_x: Screen X coordinate
            screen_y: Screen Y coordinate
            
        Returns:
            (world_x, world_y) tuple
        """
        world_x = screen_x - self.center_x
        world_y = self.center_y - screen_y  # Flip Y axis
        return world_x, world_y
    
    def draw_shape(self, shape: Shape, color: tuple = Color.WHITE, 
                  line_width: int = 2):
        """
        Draw a shape (polygon).
        
        Args:
            shape: Shape object to draw
            color: Color tuple (R, G, B)
            line_width: Width of line in pixels
        """
        vertices = shape.get_xy_vertices()
        
        if len(vertices) < 2:
            return
        
        # Convert world coordinates to screen coordinates
        screen_vertices = []
        for x, y in vertices:
            sx, sy = self.world_to_screen(x, y)
            screen_vertices.append((sx, sy))
        
        # Draw polygon
        if len(screen_vertices) >= 3:
            # Fill polygon
            pygame.draw.polygon(self.screen, color, screen_vertices, 0)
            
            # Draw outline with different color for better visibility
            outline_color = tuple(min(255, c + 100) for c in color)
            pygame.draw.polygon(self.screen, outline_color, screen_vertices, line_width)
    
    def draw_shape_outline(self, shape: Shape, color: tuple = Color.WHITE, 
                          line_width: int = 1):
        """
        Draw only the outline of a shape (no fill).
        
        Args:
            shape: Shape object to draw
            color: Color tuple (R, G, B)
            line_width: Width of line in pixels
        """
        vertices = shape.get_xy_vertices()
        
        if len(vertices) < 2:
            return
        
        # Convert to screen coordinates
        screen_vertices = []
        for x, y in vertices:
            sx, sy = self.world_to_screen(x, y)
            screen_vertices.append((sx, sy))
        
        # Draw outline
        pygame.draw.polygon(self.screen, color, screen_vertices, line_width)
    
    def draw_shape_vertices(self, shape: Shape, color: tuple = Color.YELLOW, 
                           radius: int = 4, hovered_index: int = None):
        """
        Draw vertices of a shape as circles and highlight hovered vertex.
        Args:
            shape: Shape object
            color: Color tuple (R, G, B)
            radius: Radius of vertex circles
            hovered_index: Optional index of vertex to highlight
        """
        vertices = shape.get_xy_vertices()
        if vertices is None or len(vertices) == 0:
            return

        for i, (x, y) in enumerate(vertices):
            sx, sy = self.world_to_screen(x, y)
            if hovered_index is not None and i == hovered_index:
                # highlight hovered vertex
                pygame.draw.circle(self.screen, Color.RED, (sx, sy), radius + 3)
                # label coordinates
                coord_text = f"({x:.1f}, {y:.1f})"
                self.draw_text(coord_text, sx + 8, sy - 8, Color.WHITE, "small")
            else:
                pygame.draw.circle(self.screen, color, (sx, sy), radius)
    
    def draw_point(self, x: float, y: float, color: tuple = Color.RED, 
                  radius: int = 5):
        """
        Draw a point in world coordinates.
        
        Args:
            x: World X coordinate
            y: World Y coordinate
            color: Color tuple (R, G, B)
            radius: Radius of point circle
        """
        sx, sy = self.world_to_screen(x, y)
        pygame.draw.circle(self.screen, color, (sx, sy), radius)
    
    def draw_text(self, text: str, x: int, y: int, 
                 color: tuple = Color.WHITE, size: str = "small"):
        """
        Draw text at screen coordinates.
        
        Args:
            text: Text to draw
            x: Screen X coordinate
            y: Screen Y coordinate
            color: Color tuple (R, G, B)
            size: "small", "medium", or "large"
        """
        if size == "large":
            font = self.font_large
        elif size == "medium":
            font = self.font_medium
        else:
            font = self.font_small
        
        surface = font.render(text, True, color)
        self.screen.blit(surface, (x, y))
    
    def draw_multiline_text(self, text: str, x: int, y: int,
                          color: tuple = Color.WHITE, size: str = "small",
                          line_spacing: int = 5):
        """
        Draw multi-line text.
        
        Args:
            text: Multi-line text string (use \\n for newlines)
            x: Screen X coordinate
            y: Screen Y coordinate
            color: Color tuple (R, G, B)
            size: "small", "medium", or "large"
            line_spacing: Pixels between lines
        """
        if size == "large":
            font = self.font_large
        elif size == "medium":
            font = self.font_medium
        else:
            font = self.font_small
        
        lines = text.split('\n')
        for i, line in enumerate(lines):
            surface = font.render(line, True, color)
            self.screen.blit(surface, (x, y + i * (font.get_height() + line_spacing)))
    
    def draw_ui_panel(self, shape: Shape, show_matrix: bool = False, pending_action: str = None):
        """
        Draw UI information panel.
        
        Args:
            shape: Shape object to display info for
            show_matrix: Whether to show transformation matrix
        """
        panel_x = 10
        panel_y = 10
        
        # Transformation name
        trans_text = f"Transform: {shape.get_transformation_name()}"
        self.draw_text(trans_text, panel_x, panel_y, Color.CYAN, "medium")
        
        # Shape center
        center = shape.center()
        center_text = f"Center: ({center[0]:.1f}, {center[1]:.1f})"
        self.draw_text(center_text, panel_x, panel_y + 30, Color.GREEN, "small")
        
        # Show matrix if requested
        if show_matrix:
            matrix = shape.get_transformation_matrix()
            matrix_str = create_transformation_string(matrix)
            matrix_lines = f"Matrix:\n{matrix_str}"
            self.draw_multiline_text(matrix_lines, panel_x, panel_y + 60, 
                                   Color.MAGENTA, "small", line_spacing=2)
        # Pending action indicator
        if pending_action:
            self.draw_text(f"Mode: {pending_action}", panel_x + 180, panel_y + 8, Color.YELLOW, "small")
    
    def draw_help_panel(self, x: int, y: int):
        """
        Draw help/controls panel.
        
        Args:
            x: Screen X coordinate of panel
            y: Screen Y coordinate of panel
        """
        help_text = """CONTROLS:
Arrow Keys: Translate
R + nums: Rotate
V + nums: Scale
H + nums: Shear
F + key: Reflect (X/Y/O)
SPACE: Reset
M: Toggle Matrix
G: Toggle Grid
T/S/E/P/C: Change shape"""
        
        self.draw_multiline_text(help_text, x, y, Color.YELLOW, "small", line_spacing=3)
    
    def draw_center_point(self, color: tuple = Color.RED, radius: int = 6):
        """Draw a marker at the world origin (screen center)."""
        pygame.draw.circle(self.screen, color, 
                          (self.center_x, self.center_y), radius)
    
    def draw_circle(self, center_x: float, center_y: float, radius: float, 
                   color: tuple = Color.CYAN, width: int = 1):
        """
        Draw a circle in world coordinates.
        
        Args:
            center_x: World X coordinate of center
            center_y: World Y coordinate of center
            radius: World radius
            color: Color tuple (R, G, B)
            width: Line width (0 = filled)
        """
        sx, sy = self.world_to_screen(center_x, center_y)
        pygame.draw.circle(self.screen, color, (sx, sy), int(radius), width)
    
    def draw_line(self, x1: float, y1: float, x2: float, y2: float,
                 color: tuple = Color.CYAN, width: int = 1):
        """
        Draw a line in world coordinates.
        
        Args:
            x1, y1: World coordinates of first point
            x2, y2: World coordinates of second point
            color: Color tuple (R, G, B)
            width: Line width
        """
        sx1, sy1 = self.world_to_screen(x1, y1)
        sx2, sy2 = self.world_to_screen(x2, y2)
        pygame.draw.line(self.screen, color, (sx1, sy1), (sx2, sy2), width)
