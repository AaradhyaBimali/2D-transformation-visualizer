"""
2D Transformation Visualizer
Main application file demonstrating 2D affine transformations using homogeneous coordinates.

This application visualizes translation, rotation, scaling, reflection, and shear
transformations on 2D shapes using 3x3 transformation matrices.

CONTROLS:
  Arrow Keys     - Translate shape (prompts for distance)
  R              - Rotate (prompts for angle in degrees)
  V              - Scale (prompts for scale factor)
  H              - Shear (prompts for shear factor)
  F + key        - Reflect: F+X (X-axis), F+Y (Y-axis), F+O (Origin)
  SPACE          - Reset shape to original
  M              - Toggle matrix display
  G              - Toggle grid display
  T/S/E/P/C      - Change shape (T=triangle, S=square, E=ellipse, P=pentagon, C=circle)
  I              - Input mode (add custom vertices)
  ?              - Show help
  ESC            - Exit

Author: 3rd Semester Computer Graphics Project
Date: 2026
"""

import pygame
import sys
import math
from shape import Shape
from renderer import Renderer, Color
from transform import TransformationMatrix
import numpy as np


# Constants
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800
FPS = 60
ANIMATION_STEPS = 15

# Transformation scale factors (for keyboard input)
TRANSLATION_STEP = 20  # pixels
ROTATION_STEP = 15     # degrees
SCALE_STEP = 0.2       # factor
SHEAR_STEP = 0.15      # factor


class TransformationVisualizer:
    """Main application class."""
    
    def __init__(self):
        """Initialize the application."""
        pygame.init()
        pygame.display.set_caption("2D Transformation Visualizer")
        
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Initialize renderer
        self.renderer = Renderer(self.screen, WINDOW_WIDTH, WINDOW_HEIGHT)
        
        # Create default shape
        self.shape = Shape(shape_type="triangle")
        self.shape_type = "triangle"
        
        # UI state
        self.show_matrix = False
        self.show_grid = True
        self.show_help = False
        self.show_original = True
        # Pending input action for multi-key commands (e.g., R then 1-9)
        self.pending_action = None
        
        # Animation state
        self.animating = False
        self.animation_steps = []
        self.animation_index = 0
        # Interactive input mode for adding custom vertices
        self.input_mode = False
        self.input_vertices = []  # list of (x,y) in world coords
        # Hover state
        self.hovered_index = None
        
        # Numeric input state (for transformations)
        self.awaiting_numeric_input = False
        self.numeric_input_buffer = ""
        self.numeric_input_prompt = ""
        self.numeric_input_action = None
        self.numeric_input_default = 0
        
        print("=" * 60)
        print("2D TRANSFORMATION VISUALIZER")
        print("=" * 60)
        print("\nShape created: {} (vertices: {})".format(
            self.shape_type.upper(), len(self.shape.get_vertices())))
        print("\nPress '?' for help or ESC to exit")
        print("=" * 60)
    
    def change_shape(self, shape_type: str):
        """
        Change the active shape.
        
        Args:
            shape_type: "triangle", "square", "ellipse", "pentagon", or "circle"
        """
        if shape_type.lower() == "square":
            self.shape = Shape(shape_type="square")
            self.shape_type = "square"
        elif shape_type.lower() == "ellipse":
            self.shape = Shape(shape_type="ellipse")
            self.shape_type = "ellipse"
        elif shape_type.lower() == "pentagon":
            self.shape = Shape(shape_type="pentagon")
            self.shape_type = "pentagon"
        elif shape_type.lower() == "circle":
            self.shape = Shape(vertices=Shape.create_circle_vertices(100))
            self.shape_type = "circle"
        else:  # default to triangle
            self.shape = Shape(shape_type="triangle")
            self.shape_type = "triangle"
        
        print(f"✓ Shape changed to {self.shape_type.upper()}")
        print(f"  Vertices: {len(self.shape.get_vertices())}")
    
    def start_numeric_input(self, prompt: str, default: float, action: str):
        """
        Start waiting for numeric input (non-blocking).
        
        Args:
            prompt: Display prompt
            default: Default value if Enter pressed with no input
            action: Action to perform ('translate_x_pos', 'translate_x_neg', etc.)
        """
        self.awaiting_numeric_input = True
        self.numeric_input_buffer = ""
        self.numeric_input_prompt = prompt
        self.numeric_input_action = action
        self.numeric_input_default = default
        print(f"\n{prompt}")
        print(f"(Enter value or press Enter for {default})")
    
    def process_numeric_input(self, input_str: str):
        """
        Process the numeric input and execute the transformation.
        
        Args:
            input_str: The user's input string
        """
        try:
            if input_str.strip() == "":
                value = self.numeric_input_default
            else:
                value = float(input_str)
        except ValueError:
            print("Invalid input. Using default.")
            value = self.numeric_input_default
        
        action = self.numeric_input_action
        
        if action == 'translate_x_pos':
            self._handle_translate(value, 0)
        elif action == 'translate_x_neg':
            self._handle_translate(-value, 0)
        elif action == 'translate_y_pos':
            self._handle_translate(0, value)
        elif action == 'translate_y_neg':
            self._handle_translate(0, -value)
        elif action == 'rotate':
            self._handle_rotate(value)
        elif action == 'scale':
            self._handle_scale(value)
        elif action == 'shear':
            self._handle_shear(factor_x=value)
        
        self.awaiting_numeric_input = False
        self.numeric_input_buffer = ""
        self.numeric_input_action = None
    
    def _handle_translate(self, dx: float, dy: float):
        """Handle translation transformation."""
        tx = TransformationMatrix.translation(dx, dy)
        target = tx @ self.shape.get_transformation_matrix()
        
        # Animate
        self.animating = True
        self.animation_steps = list(self.shape.animate_transformation(
            target, f"Translate ({dx:.0f}, {dy:.0f})", ANIMATION_STEPS))
        self.animation_index = 0
    
    def _handle_rotate(self, angle: float, pivot_x: float = None, pivot_y: float = None):
        """Handle rotation transformation."""
        if pivot_x is None:
            # Rotate about origin
            rot = TransformationMatrix.rotation(angle)
            trans_name = f"Rotate {angle:.0f}°"
        else:
            # Rotate about pivot point
            rot = TransformationMatrix.rotation_about_point(angle, pivot_x, pivot_y)
            trans_name = f"Rotate {angle:.0f}° about ({pivot_x:.0f}, {pivot_y:.0f})"
        
        target = rot @ self.shape.get_transformation_matrix()
        
        # Animate
        self.animating = True
        self.animation_steps = list(self.shape.animate_transformation(
            target, trans_name, ANIMATION_STEPS))
        self.animation_index = 0
    
    def _handle_scale(self, scale_x: float, scale_y: float = None):
        """Handle scaling transformation."""
        if scale_y is None:
            scale_y = scale_x  # Uniform scaling
        
        scl = TransformationMatrix.scaling(scale_x, scale_y)
        target = scl @ self.shape.get_transformation_matrix()
        
        # Animate
        self.animating = True
        self.animation_steps = list(self.shape.animate_transformation(
            target, f"Scale ({scale_x:.2f}, {scale_y:.2f})", ANIMATION_STEPS))
        self.animation_index = 0
    
    def _handle_shear(self, factor_x: float = 0, factor_y: float = 0):
        """Handle shear transformation."""
        if factor_x != 0:
            shear = TransformationMatrix.shear_x(factor_x)
            trans_name = f"Shear X: {factor_x:.2f}"
        else:
            shear = TransformationMatrix.shear_y(factor_y)
            trans_name = f"Shear Y: {factor_y:.2f}"
        
        target = shear @ self.shape.get_transformation_matrix()
        
        # Animate
        self.animating = True
        self.animation_steps = list(self.shape.animate_transformation(
            target, trans_name, ANIMATION_STEPS))
        self.animation_index = 0
    
    def _handle_reflect(self, axis: str):
        """Handle reflection transformation."""
        # Reflect about the shape centroid for intuitive mirroring
        cx, cy = self.shape.center()
        if axis.upper() == 'X':
            base_ref = TransformationMatrix.reflection_x()
            trans_name = "Reflect across shape X-axis"
        elif axis.upper() == 'Y':
            base_ref = TransformationMatrix.reflection_y()
            trans_name = "Reflect across shape Y-axis"
        elif axis.upper() == 'O':
            base_ref = TransformationMatrix.reflection_origin()
            trans_name = "Reflect through Origin"
        else:
            return

        t_to_origin = TransformationMatrix.translation(-cx, -cy)
        t_back = TransformationMatrix.translation(cx, cy)
        ref = t_back @ base_ref @ t_to_origin

        target = ref @ self.shape.get_transformation_matrix()
        
        # Animate
        self.animating = True
        self.animation_steps = list(self.shape.animate_transformation(
            target, trans_name, ANIMATION_STEPS))
        self.animation_index = 0
    
    def handle_input(self):
        """Handle keyboard and mouse input."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            # Mouse input for interactive vertex input
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.input_mode:
                    # left click to add point, right click to finish
                    if event.button == 1:
                        mx, my = event.pos
                        wx, wy = self.renderer.screen_to_world(mx, my)
                        self.input_vertices.append((wx, wy))
                        print(f"+ Added vertex ({wx:.1f}, {wy:.1f})")
                    elif event.button == 3:
                        # finalize on right click
                        self._finalize_input_shape()
                else:
                    # normal mouse handling could go here
                    pass
            
            if event.type == pygame.KEYDOWN:
                key = event.key
                
                # Handle numeric input if awaiting it
                if self.awaiting_numeric_input:
                    if key == pygame.K_RETURN:
                        # Finish numeric input
                        self.process_numeric_input(self.numeric_input_buffer)
                    elif key == pygame.K_BACKSPACE:
                        # Delete last character
                        self.numeric_input_buffer = self.numeric_input_buffer[:-1]
                    elif key == pygame.K_MINUS:
                        self.numeric_input_buffer += "-"
                    elif key == pygame.K_PERIOD:
                        self.numeric_input_buffer += "."
                    elif pygame.K_0 <= key <= pygame.K_9:
                        # Add digit
                        digit = chr(ord('0') + (key - pygame.K_0))
                        self.numeric_input_buffer += digit
                    elif key == pygame.K_ESCAPE:
                        # Cancel input
                        print("Input cancelled.")
                        self.awaiting_numeric_input = False
                        self.numeric_input_buffer = ""
                    continue
                
                # Exit
                if key == pygame.K_ESCAPE:
                    self.running = False
                
                # Reset shape
                elif key == pygame.K_SPACE:
                    self.shape.reset()
                    print("✓ Shape reset to original")
                
                # Toggle display options
                elif key == pygame.K_m:
                    self.show_matrix = not self.show_matrix
                    print(f"Matrix display: {'ON' if self.show_matrix else 'OFF'}")
                
                elif key == pygame.K_g:
                    self.show_grid = not self.show_grid
                    print(f"Grid display: {'ON' if self.show_grid else 'OFF'}")
                
                elif key == pygame.K_o:
                    self.show_original = not self.show_original
                    print(f"Original shape: {'ON' if self.show_original else 'OFF'}")
                
                elif key == pygame.K_QUESTION:
                    self.show_help = not self.show_help

                # Toggle interactive input mode
                elif key == pygame.K_i:
                    self.input_mode = not self.input_mode
                    if self.input_mode:
                        self.input_vertices = []
                        print("Input mode ON: Left-click to add points, Right-click or ENTER to finish")
                    else:
                        print("Input mode OFF")

                # Finalize input with Enter
                elif key == pygame.K_RETURN and self.input_mode:
                    self._finalize_input_shape()
                
                # If a pending action exists, handle it first (e.g., reflect mode expects X/Y/O)
                if self.pending_action == 'reflect' and key in (pygame.K_x, pygame.K_y, pygame.K_o):
                    if key == pygame.K_x:
                        self._handle_reflect('X')
                    elif key == pygame.K_y:
                        self._handle_reflect('Y')
                    elif key == pygame.K_o:
                        self._handle_reflect('O')
                    self.pending_action = None
                    continue

                # Change shape (only when no pending action)
                elif self.pending_action is None and key == pygame.K_t:
                    self.change_shape("triangle")
                elif self.pending_action is None and key == pygame.K_s:
                    self.change_shape("square")
                elif self.pending_action is None and key == pygame.K_e:
                    self.change_shape("ellipse")
                elif self.pending_action is None and key == pygame.K_p:
                    self.change_shape("pentagon")
                elif self.pending_action is None and key == pygame.K_c:
                    self.change_shape("circle")
                
                # Translation (Arrow keys)
                elif key == pygame.K_LEFT:
                    self.start_numeric_input("Translation distance (pixels)", TRANSLATION_STEP, 'translate_x_neg')
                elif key == pygame.K_RIGHT:
                    self.start_numeric_input("Translation distance (pixels)", TRANSLATION_STEP, 'translate_x_pos')
                elif key == pygame.K_UP:
                    self.start_numeric_input("Translation distance (pixels)", TRANSLATION_STEP, 'translate_y_pos')
                elif key == pygame.K_DOWN:
                    self.start_numeric_input("Translation distance (pixels)", TRANSLATION_STEP, 'translate_y_neg')
                
                # Rotation (R)
                elif key == pygame.K_r:
                    self.start_numeric_input("Rotation angle (degrees)", ROTATION_STEP, 'rotate')
                
                # Scaling (V)
                elif key == pygame.K_v:
                    self.start_numeric_input("Scale factor (1.0 = no change)", 1.0 + SCALE_STEP, 'scale')
                
                # Reflection
                elif key == pygame.K_f:
                    # Enter reflect mode; next letter chooses axis
                    self.pending_action = 'reflect'
                    pygame.event.clear()
                    print("Reflect mode: Press X (X-axis), Y (Y-axis), or O (Origin)")
                
                # Shear (H)
                elif key == pygame.K_h:
                    self.start_numeric_input("Shear factor", SHEAR_STEP, 'shear')

                # Reflect axis keys when in reflect mode
                elif key in (pygame.K_x, pygame.K_y, pygame.K_o):
                    if self.pending_action == 'reflect':
                        if key == pygame.K_x:
                            self._handle_reflect('X')
                        elif key == pygame.K_y:
                            self._handle_reflect('Y')
                        elif key == pygame.K_o:
                            self._handle_reflect('O')
                        self.pending_action = None
                
                # Help
                elif key == pygame.K_SLASH:  # ? key
                    self.show_help = not self.show_help
    
    def update(self):
        """Update simulation state."""
        # Handle animation
        if self.animating and self.animation_steps:
            if self.animation_index < len(self.animation_steps):
                vertices = self.animation_steps[self.animation_index]
                self.shape.current_vertices = vertices.copy()
                self.animation_index += 1
            else:
                self.animating = False
                self.animation_index = 0
        # Hover detection (mouse)
        mx, my = pygame.mouse.get_pos()
        wx, wy = self.renderer.screen_to_world(mx, my)
        self.hovered_index = None
        verts = self.shape.get_xy_vertices()
        if verts is not None and len(verts) > 0:
            # find closest vertex within threshold (world units)
            dists = ((verts - np.array([wx, wy]))**2).sum(axis=1)
            idx = int(dists.argmin())
            if dists[idx] <= (12.0**2):
                self.hovered_index = idx
    
    def render(self):
        """Render the scene."""
        # Clear screen
        self.renderer.clear()
        
        # Draw grid and axes
        if self.show_grid:
            self.renderer.draw_grid()
        self.renderer.draw_axes()
        self.renderer.draw_center_point()
        
        # Draw original shape (light)
        if self.show_original:
            original_shape = Shape(self.shape.original_vertices, shape_type="custom")
            self.renderer.draw_shape_outline(original_shape, Color.GRAY, 1)
        
        # Draw current transformed shape (bright)
        self.renderer.draw_shape(self.shape, Color.CYAN, 2)
        self.renderer.draw_shape_vertices(self.shape, Color.YELLOW, 4, hovered_index=self.hovered_index)
        
        # Draw UI panel (include pending action)
        self.renderer.draw_ui_panel(self.shape, self.show_matrix, self.pending_action)
        
        # Draw help if requested
        if self.show_help:
            self.renderer.draw_help_panel(10, 400)

        # Draw input-mode preview
        if self.input_mode and self.input_vertices:
            pts = [self.renderer.world_to_screen(x, y) for x, y in self.input_vertices]
            # draw small circles and connecting lines
            for p in pts:
                pygame.draw.circle(self.screen, Color.ORANGE, p, 4)
            if len(pts) > 1:
                pygame.draw.lines(self.screen, Color.ORANGE, False, pts, 2)
            self.renderer.draw_text('Input mode: Left-click to add, Right-click/Enter to finish', 10, 200, Color.YELLOW, 'small')
        
        # Draw numeric input prompt if waiting for input
        if self.awaiting_numeric_input:
            # Draw semi-transparent overlay
            overlay = pygame.Surface((WINDOW_WIDTH, 150))
            overlay.set_alpha(220)
            overlay.fill((30, 30, 30))
            self.screen.blit(overlay, (0, WINDOW_HEIGHT - 150))
            
            # Draw prompt and input
            self.renderer.draw_text(self.numeric_input_prompt, 20, WINDOW_HEIGHT - 130, Color.CYAN, 'normal')
            self.renderer.draw_text(f"Input: [{self.numeric_input_buffer}]", 20, WINDOW_HEIGHT - 95, Color.YELLOW, 'normal')
            self.renderer.draw_text(f"(Default: {self.numeric_input_default}) | Press ENTER to confirm, ESC to cancel", 20, WINDOW_HEIGHT - 60, Color.GREEN, 'small')
        
        # Display FPS
        fps = int(self.clock.get_fps())
        self.renderer.draw_text(f"FPS: {fps}", WINDOW_WIDTH - 100, 10, 
                              Color.GREEN, "small")
        
        # Update display
        pygame.display.flip()
    
    def run(self):
        """Main application loop."""
        print("\n" + "=" * 60)
        print("APPLICATION STARTED")
        print("=" * 60)
        
        while self.running:
            self.handle_input()
            self.update()
            self.render()
            
            self.clock.tick(FPS)
        
        self._cleanup()
    
    def _cleanup(self):
        """Clean up before exit."""
        pygame.quit()
        print("\n" + "=" * 60)
        print("APPLICATION CLOSED")
        print("=" * 60)

    def _finalize_input_shape(self):
        """Create a new shape from collected input vertices."""
        if not self.input_vertices:
            print("No vertices collected; input cancelled")
            self.input_mode = False
            return
        arr = np.array([[x, y, 1.0] for x, y in self.input_vertices], dtype=float)
        self.shape = Shape(vertices=arr, shape_type="custom")
        self.shape_type = "custom"
        print(f"✓ Created custom shape with {len(self.input_vertices)} vertices")
        self.input_vertices = []
        self.input_mode = False


def main():
    """Entry point."""
    try:
        app = TransformationVisualizer()
        app.run()
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        pygame.quit()
        sys.exit(1)


if __name__ == "__main__":
    main()
