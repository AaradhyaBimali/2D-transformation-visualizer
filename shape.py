"""
Shape Module
Defines the Shape class that stores vertices and applies transformations.
"""

import numpy as np
from transform import TransformationMatrix


class Shape:
    """Represents a 2D polygon shape with vertices and transformations."""
    
    # Predefined shape templates
    TRIANGLE = np.array([
        [0, 100, 1],      # Top vertex
        [-100, -100, 1],  # Bottom-left
        [100, -100, 1]    # Bottom-right
    ], dtype=np.float32)
    
    SQUARE = np.array([
        [-80, -80, 1],
        [80, -80, 1],
        [80, 80, 1],
        [-80, 80, 1]
    ], dtype=np.float32)
    
    PENTAGON = np.array([
        [0, 120, 1],                                    # Top
        [114, 37, 1],                                   # Top-right
        [70, -97, 1],                                   # Bottom-right
        [-70, -97, 1],                                  # Bottom-left
        [-114, 37, 1]                                   # Top-left
    ], dtype=np.float32)
    
    @staticmethod
    def create_ellipse_vertices(rx: float = 100, ry: float = 60, num_points: int = 48) -> np.ndarray:
        """
        Create vertices for an ellipse (horizontal major axis).
        
        Args:
            rx: Horizontal semi-axis
            ry: Vertical semi-axis
            num_points: Number of points to approximate ellipse
            
        Returns:
            Nx3 numpy array of homogeneous vertices
        """
        angles = np.linspace(0, 2 * np.pi, num_points, endpoint=False)
        x = rx * np.cos(angles)
        y = ry * np.sin(angles)
        ones = np.ones(num_points)
        vertices = np.column_stack((x, y, ones))
        return vertices.astype(np.float32)
    
    def __init__(self, vertices: np.ndarray = None, shape_type: str = "triangle"):
        """
        Initialize a shape with vertices.
        
        Args:
            vertices: Nx3 numpy array of homogeneous vertices. If None, uses predefined shape
            shape_type: "triangle", "square", or "pentagon" (used if vertices is None)
        """
        if vertices is None:
            # Use predefined shape
            if shape_type.lower() == "square":
                self.original_vertices = self.SQUARE.copy()
            elif shape_type.lower() == "pentagon":
                self.original_vertices = self.PENTAGON.copy()
            elif shape_type.lower() == "ellipse":
                self.original_vertices = self.create_ellipse_vertices()
            else:  # Default to triangle
                self.original_vertices = self.TRIANGLE.copy()
        else:
            # Ensure vertices are in homogeneous coordinate format (Nx3 with last column = 1)
            if vertices.shape[1] != 3:
                raise ValueError("Vertices must be Nx3 in homogeneous coordinate format")
            self.original_vertices = vertices.astype(np.float32).copy()
        
        # Current transformed vertices (start as copy of original)
        self.current_vertices = self.original_vertices.copy()
        
        # Accumulated transformation matrix
        self.transformation_matrix = TransformationMatrix.identity()
        
        # Current transformation (for animation)
        self.current_transformation = TransformationMatrix.identity()
        
        # Name of the last transformation applied
        self.last_transformation_name = "None"
    
    def reset(self):
        """Reset shape to original state."""
        self.current_vertices = self.original_vertices.copy()
        self.transformation_matrix = TransformationMatrix.identity()
        self.current_transformation = TransformationMatrix.identity()
        self.last_transformation_name = "Reset"
    
    def apply_transformation(self, transformation: np.ndarray, name: str = "Transform"):
        """
        Apply a transformation to the shape, updating current vertices.
        
        Args:
            transformation: 3x3 transformation matrix
            name: Name of the transformation for display
        """
        self.transformation_matrix = transformation @ self.transformation_matrix
        self.current_vertices = TransformationMatrix.apply_to_vertices(
            self.original_vertices, 
            self.transformation_matrix
        )
        self.last_transformation_name = name
    
    def animate_transformation(self, target_transformation: np.ndarray, 
                              name: str, steps: int = 15):
        """
        Smoothly animate transformation over multiple steps.
        
        Args:
            target_transformation: Target 3x3 transformation matrix
            name: Name of the transformation
            steps: Number of animation frames
            
        Returns:
            Generator yielding intermediate vertices for each frame
        """
        self.last_transformation_name = name
        
        for step in range(steps + 1):
            t = step / steps  # 0 to 1
            
            # Interpolate between current and target transformation
            intermediate = TransformationMatrix.interpolate(
                self.transformation_matrix,
                target_transformation,
                t
            )
            
            # Update vertices for this frame
            self.current_vertices = TransformationMatrix.apply_to_vertices(
                self.original_vertices,
                intermediate
            )
            
            yield self.current_vertices.copy()
        
        # Finalize
        self.transformation_matrix = target_transformation
    
    def get_vertices(self) -> np.ndarray:
        """
        Get current transformed vertices.
        
        Returns:
            Nx3 numpy array of current vertices in homogeneous coordinates
        """
        return self.current_vertices.copy()
    
    def get_xy_vertices(self) -> np.ndarray:
        """
        Get current vertices in (x, y) format (without homogeneous coordinate).
        
        Returns:
            Nx2 numpy array of (x, y) coordinates
        """
        return self.current_vertices[:, :2]
    
    def get_original_xy_vertices(self) -> np.ndarray:
        """
        Get original vertices in (x, y) format.
        
        Returns:
            Nx2 numpy array of original (x, y) coordinates
        """
        return self.original_vertices[:, :2]
    
    def center(self) -> np.ndarray:
        """
        Calculate the centroid (center) of the shape.
        
        Returns:
            [x, y] center coordinate
        """
        xy_vertices = self.get_xy_vertices()
        return xy_vertices.mean(axis=0)
    
    def original_center(self) -> np.ndarray:
        """
        Calculate the centroid of the original shape.
        
        Returns:
            [x, y] center coordinate
        """
        xy_vertices = self.get_original_xy_vertices()
        return xy_vertices.mean(axis=0)
    
    def get_bounding_box(self) -> tuple:
        """
        Calculate axis-aligned bounding box of current shape.
        
        Returns:
            Tuple (min_x, max_x, min_y, max_y)
        """
        xy = self.get_xy_vertices()
        return (xy[:, 0].min(), xy[:, 0].max(), 
                xy[:, 1].min(), xy[:, 1].max())
    
    def get_transformation_matrix(self) -> np.ndarray:
        """Get the accumulated transformation matrix."""
        return self.transformation_matrix.copy()
    
    def get_transformation_name(self) -> str:
        """Get name of last transformation applied."""
        return self.last_transformation_name
    
    @staticmethod
    def create_circle_vertices(radius: float, num_points: int = 32) -> np.ndarray:
        """
        Create vertices for a circle (as regular polygon).
        
        Args:
            radius: Radius of the circle
            num_points: Number of points to approximate circle
            
        Returns:
            Nx3 numpy array of homogeneous vertices
        """
        angles = np.linspace(0, 2 * np.pi, num_points, endpoint=False)
        x = radius * np.cos(angles)
        y = radius * np.sin(angles)
        ones = np.ones(num_points)
        
        vertices = np.column_stack((x, y, ones))
        return vertices.astype(np.float32)
    
    @staticmethod
    def create_star_vertices(outer_radius: float, inner_radius: float, 
                            num_points: int = 5) -> np.ndarray:
        """
        Create vertices for a star shape.
        
        Args:
            outer_radius: Radius to outer points
            inner_radius: Radius to inner points
            num_points: Number of points on star
            
        Returns:
            Nx3 numpy array of homogeneous vertices
        """
        vertices = []
        for i in range(num_points * 2):
            angle = (i * np.pi) / num_points
            if i % 2 == 0:
                radius = outer_radius
            else:
                radius = inner_radius
            
            x = radius * np.cos(angle)
            y = radius * np.sin(angle)
            vertices.append([x, y, 1.0])
        
        return np.array(vertices, dtype=np.float32)
