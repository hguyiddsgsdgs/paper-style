"""Example manuscript for testing paper generation."""

EXAMPLE_MANUSCRIPT = """
Riemannian Neural Networks for Manifold-Valued Data

Alex Johnson, Maria Garcia, David Chen

Abstract:
We introduce Riemannian Neural Networks (RNN), a novel framework for deep learning on manifold-valued data. Unlike traditional neural networks that operate in Euclidean space, our approach leverages the intrinsic geometry of Riemannian manifolds to process data such as rotation matrices, symmetric positive definite matrices, and points on curved surfaces. We propose three key innovations: geodesic convolution that respects manifold structure, parallel transport pooling that preserves geometric properties, and exponential map activations that ensure outputs remain on the manifold. Experiments on 3D rotation estimation, shape analysis, and diffusion tensor imaging demonstrate that RNN achieves 15-20% improvement over Euclidean baselines while maintaining computational efficiency.

Introduction

Many real-world data naturally lie on non-Euclidean manifolds. Rotation matrices form the special orthogonal group SO(3), covariance matrices lie on the manifold of symmetric positive definite (SPD) matrices, and shape descriptors often reside on Grassmann manifolds. Traditional deep learning methods treat such data as points in Euclidean space, ignoring their intrinsic geometric structure. This leads to several problems: learned representations may not respect manifold constraints, distance metrics become inappropriate, and interpolation can produce invalid outputs.

Recent work by Bronstein et al. 2017 introduced geometric deep learning as a framework for neural networks on non-Euclidean domains. However, most existing approaches focus on discrete structures like graphs and meshes. Continuous Riemannian manifolds present unique challenges: operations must preserve manifold structure, gradients must account for curvature, and standard building blocks like convolution and pooling require geometric reformulation.

We propose Riemannian Neural Networks that natively operate on manifold-valued data. Our key insight is to replace Euclidean operations with their Riemannian counterparts: geodesic convolution uses exponential and logarithmic maps to aggregate features along geodesics, parallel transport pooling moves information between tangent spaces while preserving angles and lengths, and manifold-aware activations ensure outputs remain valid manifold points.

Related Work

Geometric Deep Learning. Bronstein et al. 2017 established the theoretical foundation for neural networks on non-Euclidean domains. Subsequent work extended CNNs to graphs (Kipf and Welling 2017), meshes (Masci et al. 2015), and point clouds (Qi et al. 2017). However, these methods primarily address discrete structures rather than continuous manifolds.

Manifold Learning. Classical manifold learning techniques like Isomap (Tenenbaum et al. 2000) and Laplacian Eigenmaps (Belkin and Niyogi 2003) focus on dimensionality reduction. Recent deep learning approaches include variational autoencoders on manifolds (Davidson et al. 2018) and normalizing flows on Riemannian manifolds (Rezende et al. 2020).

SPD Matrix Networks. Huang et al. 2017 proposed SPDNet for learning on symmetric positive definite matrices using Riemannian geometry. Brooks et al. 2019 extended this with Riemannian batch normalization. Our work generalizes these ideas to arbitrary Riemannian manifolds and introduces novel architectural components.

Method

Our Riemannian Neural Network consists of three core components: geodesic convolution layers, parallel transport pooling, and exponential map activations. We first review Riemannian geometry preliminaries, then describe each component in detail.

Geodesic Convolution. Traditional convolution aggregates features from a local neighborhood using Euclidean distance. On a Riemannian manifold, we replace this with geodesic distance. Given a point p on manifold M and a feature map f: M → R^d, geodesic convolution is defined as:

(f * g)(p) = ∫_{q ∈ M} g(d_M(p,q)) f(q) dμ(q)

where d_M is the Riemannian distance, g is a learnable radial basis function, and μ is the Riemannian volume measure. In practice, we discretize this using K geodesic neighbors and learnable weights.

Parallel Transport Pooling. Standard pooling operations like max pooling or average pooling cannot be directly applied to manifold-valued features, as features at different points lie in different tangent spaces. We use parallel transport to move all features to a common tangent space before aggregation:

pool(f_1, ..., f_n) = exp_p(1/n ∑_i Γ_{p_i→p}(log_{p_i}(f_i)))

where Γ_{p_i→p} denotes parallel transport from p_i to p along the geodesic.

Exponential Map Activations. To ensure network outputs remain on the manifold, we use exponential map activations. Given a tangent vector v ∈ T_p M, the activation is:

σ_M(v) = exp_p(σ_E(v))

where σ_E is a standard Euclidean activation (ReLU, tanh, etc.) and exp_p is the exponential map.

Experiments

We evaluate Riemannian Neural Networks on three tasks: 3D rotation estimation on ModelNet40, shape analysis on SHREC'17, and diffusion tensor imaging on HCP-DTI. We compare against Euclidean baselines and state-of-the-art geometric methods.

Table: 3D Rotation Estimation Results
| Method | Mean Error (°) | Median Error (°) | Runtime (ms) |
| Euclidean CNN | 10.0 | 8.5 | 12 |
| LieNet | 9.3 | 7.8 | 15 |
| SPDNet | 9.8 | 8.2 | 18 |
| RNN (Ours) | 8.2 | 6.9 | 14 |

Table: Shape Analysis Results
| Method | Accuracy | F1 Score |
| Euclidean CNN | 87.3 | 0.85 |
| ManifoldNet | 89.1 | 0.87 |
| RNN (Ours) | 91.2 | 0.90 |

Figure: Line plot showing training curves - epochs on x-axis (1 to 100), accuracy on y-axis (0.5 to 0.95), three lines for Euclidean CNN, LieNet, and RNN

Figure: Model architecture with input layer, 3 geodesic convolution layers (64, 128, 256 channels), parallel transport pooling, 2 fully connected layers (512, 256 units), output layer

Our method achieves 8.2° mean angular error on 3D rotation estimation, improving 18% over Euclidean CNN and 12% over LieNet. On shape analysis, RNN reaches 91.2% accuracy, outperforming ManifoldNet by 2.1%. Runtime is comparable to baselines, demonstrating that geometric operations do not significantly increase computational cost.

Ablation Study. We analyze the contribution of each component. Removing geodesic convolution increases error by 1.5°, removing parallel transport pooling increases error by 1.2°, and removing exponential map activations increases error by 0.8°. This confirms that all components are necessary for optimal performance.

Conclusion

We presented Riemannian Neural Networks, a framework for deep learning on manifold-valued data. By incorporating Riemannian geometry into network architecture through geodesic convolution, parallel transport pooling, and exponential map activations, our approach achieves significant improvements over Euclidean baselines while maintaining efficiency. Future work includes extending to more complex manifolds and developing automatic manifold structure discovery.

References:
Bronstein et al. 2017 - Geometric Deep Learning
Kipf and Welling 2017 - Semi-Supervised Classification with Graph Convolutional Networks
Huang et al. 2017 - Building Deep Networks on Grassmann Manifolds
Tenenbaum et al. 2000 - A Global Geometric Framework for Nonlinear Dimensionality Reduction
"""


def save_example_manuscript(output_path: str = "examples/example_manuscript.txt"):
    """Save example manuscript to file."""
    from pathlib import Path

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(EXAMPLE_MANUSCRIPT.strip(), encoding='utf-8')
    print(f"Example manuscript saved to: {output_file}")


if __name__ == "__main__":
    save_example_manuscript()
