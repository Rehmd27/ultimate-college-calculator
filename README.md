# The Ultimate College Calculator

A free desktop calculator for college math. It has one tab per class, from Algebra through Differential Equations and Complex Variables, with the formulas for that class built in. It gives exact answers (like `π^2/6` instead of `1.6449`), and it draws graphs.

It runs on your own computer. There is no account, no internet connection and no AI.

## What it covers

| Tab | Examples of what it does |
| --- | --- |
| Algebra | solve equations exactly, factor, expand, polynomial roots and division, systems of equations |
| Geometry | areas, volumes and surface areas |
| Trigonometry | all six trig functions, law of sines and cosines, unit circle, identities |
| Calculus I | exact derivatives, limits, antiderivatives, critical points, tangent lines, Riemann sums |
| Calculus II | exact and improper integrals, partial fractions, series, ratio test, Taylor polynomials |
| Calculus III | vectors, partial derivatives, gradients, double and triple integrals, divergence and curl, line integrals |
| Linear Algebra | determinant, inverse, RREF, eigenvalues and eigenvectors, diagonalization, Gram-Schmidt, least squares |
| Differential Equations | first and second order solutions, initial value problems, Laplace transforms, Euler and Runge-Kutta, Fourier series |
| Statistics | confidence intervals, z and t tests, chi-square, ANOVA, regression |
| Probability | Bayes' theorem, counting, the common distributions, central limit theorem |
| Discrete Math | truth tables, counting, recurrences, modular arithmetic, base conversion |
| Number Theory & Algebra | primes, factoring, Chinese remainder theorem, primitive roots, cyclic groups, permutations |
| Numerical Analysis | bisection, Newton, secant, interpolation, numerical integration, Jacobi and Gauss-Seidel |
| Complex Variables | polar form, roots, Cauchy-Riemann check, residues, Laurent series |
| Analysis & Topology | reference cards for the definitions and theorems |
| Graphing | functions, parametric, polar, implicit curves, 3D surfaces, contour maps, slope fields, vector fields, scatter plots, histograms, box plots |

That is 242 working formulas and 53 reference cards.

## How to install it

You need [Python](https://www.python.org/downloads/) 3.10 or newer.

1. Download this repository (green **Code** button, then **Download ZIP**) and unzip it.
2. Open a terminal in the unzipped folder.
3. Install the libraries:

   ```
   python -m pip install -r requirements.txt
   ```

4. Start the calculator:

   ```
   python ultimate_calc.py
   ```

## How to use it

- Pick your class in the left sidebar.
- The middle is a normal calculator. The green keys change with the class.
- Pick a formula on the right, fill in its boxes and press **Compute**. Each box shows an example of what to type.
- Formulas with a **Graph** button also draw a picture in a separate window. You can zoom, drag and save it from the toolbar under the graph.
- The calculator keys type into whichever box you clicked last.

### Typing rules

| To type | Write it like this |
| --- | --- |
| Multiplication | `3*x`, not `3x` |
| Powers | `x^2` |
| Square root | `√(x)` (use the key) |
| Pi | `π` (use the key) |
| Infinity | `inf` |
| A list of numbers | `2, 4, 9` |
| A matrix | commas between entries, `;` between rows: `2,1; 5,3` |
| Several functions or parts | `;` between them: `sin(x); x^2/4` |
| A complex number | `3 + 4i` |

The DEG / RAD switch in the sidebar controls the trig keys. Each class starts in the mode it normally uses.

## License

Free for everyone under the [MIT License](LICENSE). Use it, share it, change it, build on it.

## Built with

Python, [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter), [SymPy](https://www.sympy.org/) and [Matplotlib](https://matplotlib.org/).

This project was built with help from Claude, an AI model made by Anthropic. The calculator itself does not use AI.
