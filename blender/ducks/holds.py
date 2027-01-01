"""holds.py: how a hand holds a rubber duck. Found with the real shapes: the palm is laid against the duck, then every finger closes until it touches him.
Duck axes: x = where he looks, y = his left, z = up, 0 = middle of his bottom; he is .176 m long. A grip = (turn of the hand, place of the wrist, thumb + fingers + spread).
low: from below against the side, thumb on the flank. palm: he sits in one hand. side: along his side, from above the edge of a box.
face: along the side when he looks at the one who holds him. push: against the corner of his breast. ..._L = left hand."""
import numpy as np
SIZE = .176
GRIP = {
    'low': ([[-0.1324, -0.989, -0.0663], [0.1158, 0.051, -0.992], [0.9844, -0.139, 0.1078]], [-0.0523, -0.0819, 0.0342], [0.35, 0.14, 0.099, 0.16, 0.199, 0.15]),
    'palm': ([[0.1052, -0.9931, -0.0517], [-0.487, -0.0062, -0.8734], [0.867, 0.1171, -0.4843]], [-0.0445, -0.0637, 0.0022], [0.2, 0.207, 0.189, 0.195, 0.178, 0.15]),
    'side': ([[-0.3496, -0.9102, -0.2221], [0.5301, 0.0033, -0.8479], [0.7725, -0.4141, 0.4814]], [-0.0851, -0.0724, 0.0778], [1.1, 1.15, 0.0, 0.0, 0.0, 0.15]),
    'face': ([[0.4108, 0.8343, 0.3677], [-0.6834, 0.0148, 0.7299], [0.6035, -0.5511, 0.5763]], [0.0858, 0.0663, 0.0564], [-0.15, 0.039, 0.021, 0.047, 0.124, 0.15]),
    'push': ([[0.2371, 0.2306, 0.9437], [-0.9565, -0.1146, 0.2683], [0.17, -0.9663, 0.1934]], [0.1167, 0.0184, 0.0141], [-0.65, 0.036, 0.251, 0.08, 0.026, 0.15]),
    'low_L': ([[0.1324, -0.989, -0.0663], [0.1158, -0.051, 0.992], [-0.9844, -0.139, 0.1078]], [-0.0523, 0.0819, 0.0341], [0.35, 0.14, 0.102, 0.16, 0.2, 0.15]),
    'palm_L': ([[-0.1052, -0.9931, -0.0517], [-0.487, 0.0062, 0.8734], [-0.867, 0.1171, -0.4843]], [-0.0445, 0.0636, 0.0023], [0.2, 0.207, 0.188, 0.195, 0.178, 0.15]),
    'side_L': ([[0.3496, -0.9102, -0.2221], [0.5301, -0.0033, 0.8479], [-0.7725, -0.4141, 0.4814]], [-0.0851, 0.0724, 0.0778], [1.1, 1.15, 0.0, 0.0, 0.0, 0.15]),
    'face_L': ([[-0.4108, 0.8343, 0.3677], [-0.6834, -0.0148, -0.7299], [-0.6035, -0.5511, 0.5763]], [0.0858, -0.0664, 0.0564], [-0.1, 0.04, 0.022, 0.048, 0.124, 0.15]),
    'push_L': ([[-0.2371, 0.2306, 0.9437], [-0.9565, 0.1146, -0.2683], [-0.17, -0.9663, 0.1934]], [0.1166, -0.0184, 0.0141], [-0.65, 0.036, 0.25, 0.08, 0.023, 0.15]),
}
GRIP = {k: tuple(np.array(v, float) for v in g) for k, g in GRIP.items()}
def hand(name, M):
    """(place of the wrist, turn of the hand, fingers) for a duck at this matrix, in the space of that matrix"""
    M = np.asarray(M, float); R, P, G = GRIP[name]; T = M[:3, :3]; T = T / np.linalg.norm(T, axis=0); return M[:3, 3] + T @ P, T @ R, G
