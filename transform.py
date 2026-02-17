"""
Transformation Matrix Module
Implements 2D affine transformations using homogeneous coordinates (3x3 matrices).

All functions return 3x3 numpy arrays representing transformation matrices
that can be composed and applied to vertices in homogeneous coordinate form.
"""

import numpy as np
import math


class TransformationMatrix:
    """Manages 2D transformation matrices using homogeneous coordinates."""
    
    @staticmethod
    def identity() -> np.ndarray:
        """
        Create identity transformation matrix.
        
        Returns:
            3x3 identity matrix
        """
        return np.array([
            [1, 0, 0],
            [0, 1, 0],
            [0, 0, 1]
        ], dtype=np.float32)
    
    @staticmethod
    def translation(tx: float, ty: float) -> np.ndarray:
        """
        Create translation matrix.
        
        Translation moves a point by (tx, ty) in screen space.
        Matrix form:
        [1  0  tx]
        [0  1  ty]
        [0  0  1 ]
        
        Args:
            tx: Translation in X direction (pixels)
            ty: Translation in Y direction (pixels)
            
        Returns:
            3x3 translation matrix
        """
        return np.array([
            [1, 0, tx],
            [0, 1, ty],
            [0, 0, 1]
        ], dtype=np.float32)
    
    @staticmethod
    def rotation(angle_degrees: float) -> np.ndarray:
        """
        Create rotation matrix about origin (0, 0).
        
        Positive angle rotates counter-clockwise.
        Matrix form (for counter-clockwise rotation):
        [cos(θ)  -sin(θ)  0]
        [sin(θ)   cos(θ)  0]
        [0        0       1]
        
        Args:
            angle_degrees: Rotation angle in degrees
            
        Returns:
            3x3 rotation matrix
        """
        # Convert to radians
        angle_rad = math.radians(angle_degrees)
        cos_a = math.cos(angle_rad)
        sin_a = math.sin(angle_rad)
        
        return np.array([
            [cos_a, -sin_a, 0],
            [sin_a,  cos_a, 0],
            [0,      0,     1]
        ], dtype=np.float32)
    
    @staticmethod
    def scaling(sx: float, sy: float) -> np.ndarray:
        """
        Create scaling matrix.
        
        Scaling is applied about origin (0, 0).
        Scale factors > 1 enlarge, < 1 shrink.
        Negative factors mirror across that axis.
        
        Matrix form:
        [sx  0   0]
        [0   sy  0]
        [0   0   1]
        
        Args:
            sx: Scale factor in X direction
            sy: Scale factor in Y direction
            
        Returns:
            3x3 scaling matrix
        """
        return np.array([
            [sx, 0,  0],
            [0,  sy, 0],
            [0,  0,  1]
        ], dtype=np.float32)
    
    @staticmethod
    def reflection_x() -> np.ndarray:
        """
        Create reflection matrix across X-axis.
        
        Reflects points across the X-axis (Y coordinates negated).
        Matrix form:
        [1   0   0]
        [0  -1   0]
        [0   0   1]
        
        Returns:
            3x3 reflection matrix
        """
        return np.array([
            [1,  0,  0],
            [0, -1,  0],
            [0,  0,  1]
        ], dtype=np.float32)
    
    @staticmethod
    def reflection_y() -> np.ndarray:
        """
        Create reflection matrix across Y-axis.
        
        Reflects points across the Y-axis (X coordinates negated).
        Matrix form:
        [-1  0   0]
        [0   1   0]
        [0   0   1]
        
        Returns:
            3x3 reflection matrix
        """
        return np.array([
            [-1, 0,  0],
            [0,  1,  0],
            [0,  0,  1]
        ], dtype=np.float32)
    
    @staticmethod
    def reflection_origin() -> np.ndarray:
        """
        Create reflection matrix through origin (180° rotation).
        
        Reflects points through the origin (both coordinates negated).
        Matrix form:
        [-1  0   0]
        [0  -1   0]
        [0   0   1]
        
        Returns:
            3x3 reflection matrix
        """
        return np.array([
            [-1, 0,  0],
            [0, -1,  0],
            [0,  0,  1]
        ], dtype=np.float32)
    
    @staticmethod
    def shear_x(factor: float) -> np.ndarray:
        """
        Create shear transformation along X direction.
        
        Shears the shape by tilting along X-axis.
        Matrix form:
        [1  factor  0]
        [0  1       0]
        [0  0       1]
        
        Args:
            factor: Shear factor (higher = more shear)
            
        Returns:
            3x3 shear matrix
        """
        return np.array([
            [1, factor, 0],
            [0, 1,      0],
            [0, 0,      1]
        ], dtype=np.float32)
    
    @staticmethod
    def shear_y(factor: float) -> np.ndarray:
        """
        Create shear transformation along Y direction.
        
        Shears the shape by tilting along Y-axis.
        Matrix form:
        [1       0  0]
        [factor  1  0]
        [0       0  1]
        
        Args:
            factor: Shear factor (higher = more shear)
            
        Returns:
            3x3 shear matrix
        """
        return np.array([
            [1, 0,      0],
            [factor, 1, 0],
            [0, 0,      1]
        ], dtype=np.float32)
    
    @staticmethod
    def rotation_about_point(angle_degrees: float, pivot_x: float, pivot_y: float) -> np.ndarray:
        """
        Create rotation matrix about an arbitrary pivot point.
        
        Strategy:
        1. Translate so pivot point is at origin
        2. Rotate about origin
        3. Translate back
        
        This is composition: T(pivot) @ R(angle) @ T(-pivot)
        
        Args:
            angle_degrees: Rotation angle in degrees
            pivot_x: X coordinate of pivot point
            pivot_y: Y coordinate of pivot point
            
        Returns:
            3x3 rotation matrix about pivot
        """
        # Translate to origin
        t_to_origin = TransformationMatrix.translation(-pivot_x, -pivot_y)
        
        # Rotate about origin
        rotation = TransformationMatrix.rotation(angle_degrees)
        
        # Translate back
        t_back = TransformationMatrix.translation(pivot_x, pivot_y)
        
        # Compose: T_back @ R @ T_to_origin
        # Matrix multiplication (right-to-left application order)
        result = t_back @ rotation @ t_to_origin
        
        return result
    
    @staticmethod
    def compose(*matrices: np.ndarray) -> np.ndarray:
        """
        Compose multiple transformation matrices.
        
        Multiplies matrices in order: M1 @ M2 @ M3 @ ...
        Results in a single transformation matrix that applies all transformations.
        
        Args:
            *matrices: Variable number of 3x3 transformation matrices
            
        Returns:
            3x3 composed transformation matrix
        """
        if not matrices:
            return TransformationMatrix.identity()
        
        result = matrices[0]
        for matrix in matrices[1:]:
            result = result @ matrix
        
        return result
    
    @staticmethod
    def apply_to_vertices(vertices: np.ndarray, transformation: np.ndarray) -> np.ndarray:
        """
        Apply transformation matrix to vertices in homogeneous coordinates.
        
        Args:
            vertices: Nx3 numpy array of homogeneous vertices [[x1, y1, 1], [x2, y2, 1], ...]
            transformation: 3x3 transformation matrix
            
        Returns:
            Nx3 numpy array of transformed vertices in homogeneous coordinates
        """
        # Each vertex v is transformed: v' = T @ v (treating v as column vector)
        # For batch: V' = (T @ V.T).T = V @ T.T
        transformed = vertices @ transformation.T
        
        return transformed
    
    @staticmethod
    def interpolate(matrix_from: np.ndarray, matrix_to: np.ndarray, 
                   t: float) -> np.ndarray:
        """
        Interpolate between two transformation matrices.
        
        Linear interpolation in matrix space. Useful for smooth animation.
        t=0 returns matrix_from, t=1 returns matrix_to, 0<t<1 gives intermediate.
        
        Args:
            matrix_from: Starting transformation matrix
            matrix_to: Ending transformation matrix
            t: Interpolation parameter (0 to 1)
            
        Returns:
            3x3 interpolated transformation matrix
        """
        return matrix_from * (1 - t) + matrix_to * t


def create_transformation_string(matrix: np.ndarray) -> str:
    """
    Create a readable string representation of a transformation matrix.
    
    Args:
        matrix: 3x3 transformation matrix
        
    Returns:
        Formatted string showing matrix values
    """
    lines = []
    for row in matrix:
        formatted_row = " ".join(f"{val:7.2f}" for val in row)
        lines.append(f"[ {formatted_row} ]")
    return "\n".join(lines)


# Convenience function for common transformations
def extract_translation(matrix: np.ndarray) -> tuple:
    """Extract translation components from transformation matrix."""
    return (matrix[0, 2], matrix[1, 2])


def extract_scale(matrix: np.ndarray) -> tuple:
    """Extract approximate scale factors from transformation matrix."""
    sx = np.linalg.norm([matrix[0, 0], matrix[1, 0]])
    sy = np.linalg.norm([matrix[0, 1], matrix[1, 1]])
    return (sx, sy)
