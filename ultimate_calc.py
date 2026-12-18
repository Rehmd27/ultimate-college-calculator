#import custom tkinter for our GUI
import customtkinter as ctk

#import math and statistics for the calculator functions
import math
import cmath
import statistics
#import re to tidy up typed text, itertools for the truth tables
import re
import itertools
#import sys and os to find the icon file, also when the app runs as a .exe
import sys
import os
#sympy (exact answers) and matplotlib (graphs) are big, so they are only loaded the first time they are needed
#######END OF IMPORTS#######

#######CALCULATOR ENGINE#######

#trig keys follow the DEG / RAD switch in the sidebar
def to_radians(angle):
    if angle_switch.get() == "DEG":
        return math.radians(angle)
    return angle

#inverse trig keys give their answer back in whatever the switch is set to
def from_radians(angle):
    if angle_switch.get() == "DEG":
        return math.degrees(angle)
    return angle

def calc_sin(angle):
    return math.sin(to_radians(angle))

def calc_cos(angle):
    return math.cos(to_radians(angle))

def calc_tan(angle):
    return math.tan(to_radians(angle))

def calc_asin(value):
    return from_radians(math.asin(value))

def calc_acos(value):
    return from_radians(math.acos(value))

def calc_atan(value):
    return from_radians(math.atan(value))

#the statistics functions behind the greek keys, each one takes a list of numbers
def calc_mean(*values):
    return statistics.fmean(values)

#lowercase sigma is the population standard deviation
def calc_sigma(*values):
    return statistics.pstdev(values)

#s is the sample standard deviation, it divides by n-1
def calc_s(*values):
    return statistics.stdev(values)

#capital sigma is the sum
def calc_sum(*values):
    return math.fsum(values)

def calc_median(*values):
    return statistics.median(values)

#sample variance
def calc_var(*values):
    return statistics.variance(values)

#factorial only works on whole numbers that are not negative
def calc_fact(n):
    if n < 0 or n != round(n):
        raise ValueError("factorial needs a whole number")
    return math.factorial(round(n))

#combinations and permutations
def calc_ncr(n, k):
    return math.comb(round(n), round(k))

def calc_npr(n, k):
    return math.perm(round(n), round(k))

#capital phi is the area to the left of z under the standard normal curve
def calc_phi(z):
    return statistics.NormalDist().cdf(z)

#the z value that has the given area to its left
def calc_invnorm(p):
    return statistics.NormalDist().inv_cdf(p)

#cube root that also works on negative numbers
def calc_cbrt(value):
    return math.copysign(abs(value) ** (1 / 3), value)

#these are the only names the calculator understands
CALC_NAMES = {
    "μ": calc_mean, "σ": calc_sigma, "s": calc_s, "Σ": calc_sum,
    "med": calc_median, "var": calc_var,
    "fact": calc_fact, "ncr": calc_ncr, "npr": calc_npr,
    "Φ": calc_phi, "invnorm": calc_invnorm,
    "sqrt": math.sqrt, "cbrt": calc_cbrt, "abs": abs, "hyp": math.hypot,
    "ln": math.log, "log": math.log10, "exp": math.exp,
    "sin": calc_sin, "cos": calc_cos, "tan": calc_tan,
    "asin": calc_asin, "acos": calc_acos, "atan": calc_atan,
    "csc": lambda a: 1 / calc_sin(a),
    "sec": lambda a: 1 / calc_cos(a),
    "cot": lambda a: 1 / calc_tan(a),
    "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
    "floor": math.floor, "ceil": math.ceil,
    "gcd": lambda a, b: math.gcd(round(a), round(b)),
    "lcm": lambda a, b: math.lcm(round(a), round(b)),
    "rad": math.radians, "deg": math.degrees,
    "π": math.pi, "e": math.e, "inf": math.inf,
}
#these are the only characters allowed on the display and in the formula boxes
#anything else gives an error instead of being run as python code
CALC_ALLOWED = set("0123456789.,+-*/^%() πμσΣΦ√abcdefghijklmnopqrstuvwxyz")

#work out a typed expression, extra is used to hand in x (and y, z, t) for the formulas that take a function
def work_out(text, extra=None):
    #refuse anything that contains a character the calculator does not use
    if not set(text) <= CALC_ALLOWED:
        raise ValueError("character not allowed")
    #turn the calculator symbols into ones python understands
    expression = text.replace("^", "**").replace("√", "sqrt")
    names = dict(CALC_NAMES)
    if extra:
        names.update(extra)
    #work it out with python's built in functions switched off and only our names available
    return float(eval(expression, {"__builtins__": {}}, names))

#turn a result into text, the + 0.0 stops a negative zero showing as -0
def show_number(value, digits=8):
    if isinstance(value, str):
        return value
    #whole numbers from the counting and number theory formulas are shown in full, however long they are
    if isinstance(value, int):
        return str(value)
    return f"{value + 0.0:.{digits}g}"

#show a list of numbers as text
def show_list(values, digits=6):
    return ",  ".join(show_number(value, digits) for value in values)

###COMPLEX NUMBERS###
#the names the complex number boxes understand, i is the imaginary unit
COMPLEX_NAMES = {
    "sqrt": cmath.sqrt, "exp": cmath.exp, "ln": cmath.log, "log": cmath.log10,
    "sin": cmath.sin, "cos": cmath.cos, "tan": cmath.tan,
    "sinh": cmath.sinh, "cosh": cmath.cosh, "tanh": cmath.tanh,
    "abs": abs, "conj": lambda z: complex(z).conjugate(), "re": lambda z: complex(z).real,
    "im": lambda z: complex(z).imag, "arg": cmath.phase, "π": math.pi, "e": math.e,
}

#work out an expression with complex numbers in it, like (3+4i)*(1-2i)
def work_out_complex(text):
    if not set(text) <= CALC_ALLOWED:
        raise ValueError("character not allowed")
    expression = text.replace("^", "**").replace("√", "sqrt")
    #python writes the imaginary unit as j, so turn every i that stands on its own into one
    expression = re.sub(r"([π)])i(?![a-z])", r"\1*1j", expression)
    expression = re.sub(r"(\d)i(?![a-z])", r"\1j", expression)
    expression = re.sub(r"(?<![a-z0-9.])i(?![a-z])", "1j", expression)
    return complex(eval(expression, {"__builtins__": {}}, COMPLEX_NAMES))

#show a complex number as a + bi
def show_complex(z, digits=6):
    z = complex(z)
    real = 0.0 if abs(z.real) < 1e-12 else z.real
    imag = 0.0 if abs(z.imag) < 1e-12 else z.imag
    if imag == 0:
        return show_number(real, digits)
    part = ("" if abs(imag) == 1 else show_number(abs(imag), digits)) + "i"
    if real == 0:
        return ("-" if imag < 0 else "") + part
    return f"{show_number(real, digits)} {'-' if imag < 0 else '+'} {part}"

###EXACT (SYMBOLIC) MATH###
#raised when sympy or matplotlib is not installed, the message tells the user what to do
class NeedsLibrary(Exception):
    pass

sympy_module = None
sympy_names = None

#load sympy the first time an exact answer is asked for
def need_sympy():
    global sympy_module, sympy_names
    if sympy_module is None:
        try:
            import sympy
        except ImportError:
            raise NeedsLibrary("Exact answers need sympy.\nInstall it with: pip install sympy")
        sympy_module = sympy
        sp = sympy
        #the letters used as variables. x y z t r u v w are real numbers, n and k are positive whole numbers
        letters = {name: sp.Symbol(name, real=True) for name in "xyztruvwabcdpq"}
        letters.update({name: sp.Symbol(name, integer=True, positive=True) for name in "nk"})
        letters["s"] = sp.Symbol("s")
        #the calculator's function names and what they mean to sympy
        sympy_names = dict(letters)
        sympy_names.update({
            "sin": sp.sin, "cos": sp.cos, "tan": sp.tan, "csc": sp.csc, "sec": sp.sec, "cot": sp.cot,
            "asin": sp.asin, "acos": sp.acos, "atan": sp.atan, "sinh": sp.sinh, "cosh": sp.cosh, "tanh": sp.tanh,
            "sqrt": sp.sqrt, "cbrt": sp.cbrt, "abs": sp.Abs, "exp": sp.exp,
            "ln": sp.log, "log": lambda value: sp.log(value, 10), "fact": sp.factorial,
            "pi": sp.pi, "e": sp.E, "inf": sp.oo, "oo": sp.oo, "i": sp.I,
        })
    return sympy_module

#one of the shared variable letters, like sym("x")
def sym(name):
    need_sympy()
    return sympy_names[name]

#turn typed text into an exact sympy expression, the real letter e stays the number e
def to_sym(text, keep_i=False):
    sp = need_sympy()
    if not set(text) <= CALC_ALLOWED:
        raise ValueError("character not allowed")
    from sympy.parsing.sympy_parser import parse_expr, standard_transformations, rationalize
    expression = text.replace("^", "**").replace("√", "sqrt").replace("π", "pi")
    names = dict(sympy_names)
    if keep_i:
        #in the complex tab z is a complex variable, not a real one
        names["z"] = sp.Symbol("z")
    else:
        #outside the complex tab i is just another letter
        names["i"] = sp.Symbol("i", real=True)
    #only our names are available, python's own built in functions are switched off
    safe = {"__builtins__": {}, "Symbol": sp.Symbol, "Integer": sp.Integer, "Float": sp.Float,
            "Rational": sp.Rational, "Function": sp.Function}
    #rationalize keeps decimals exact, so 0.5 becomes 1/2
    return parse_expr(expression, local_dict=names, global_dict=safe,
                      transformations=standard_transformations + (rationalize,))

#turn an exact answer into text written the way the calculator writes math
def sym_show(expr):
    sp = need_sympy()
    #a root that has no formula (like the roots of x^5 - x - 1) is shown as a decimal
    if hasattr(expr, "has") and expr.has(sp.CRootOf):
        expr = sp.N(expr, 8)
    text = sp.sstr(expr)
    text = text.replace("**", "^").replace("sqrt", "√").replace("log(", "ln(").replace("exp(", "e^(")
    text = re.sub(r"\bz?oo\b", "∞", text)
    text = re.sub(r"\bpi\b", "π", text)
    text = re.sub(r"\bE\b", "e", text)
    text = re.sub(r"\bI\b", "i", text)
    return text.replace("Abs(", "abs(")

#an exact answer followed by its decimal value when it is a plain number
def sym_and_decimal(expr):
    sp = need_sympy()
    text = sym_show(expr)
    if getattr(expr, "is_number", False) and not expr.has(sp.oo, sp.zoo, sp.nan):
        try:
            decimal = show_number(float(expr), 8)
            if decimal != text:
                return f"{text}  ≈ {decimal}"
        except (TypeError, ValueError):
            pass
    return text

#turn text like 1,2;3,4 into an exact matrix, rows are split by ; and entries by commas
def to_matrix(text):
    sp = need_sympy()
    rows = [row for row in re.split(r"[;\n]+", text) if row.strip()]
    grid = [[to_sym(part.strip()) for part in row.split(",") if part.strip()] for row in rows]
    if len({len(row) for row in grid}) != 1:
        raise ValueError("every row needs the same number of entries")
    return sp.Matrix(grid)

#show a matrix as lined up rows
def show_matrix(matrix):
    cells = [[sym_show(matrix[r, c]) for c in range(matrix.cols)] for r in range(matrix.rows)]
    widths = [max(len(cells[r][c]) for r in range(matrix.rows)) for c in range(matrix.cols)]
    return "\n".join("[ " + "  ".join(cells[r][c].rjust(widths[c]) for c in range(matrix.cols)) + " ]"
                     for r in range(matrix.rows))

#exact numbers can get very long (cube roots inside cube roots), then the decimal is easier to read
def tidy(expr):
    sp = need_sympy()
    if len(sp.sstr(expr)) > 40 and getattr(expr, "is_number", False):
        return sp.N(expr, 6)
    return expr

#######END OF CALCULATOR ENGINE#######

#######FORMULA FUNCTIONS#######
#formulas that need more than one line of work live here, the short ones are lambdas in the tables below

#the decimal value of an exact number
def fnum(expr):
    return float(need_sympy().N(expr))

###HELPERS FOR THE STATISTICS CURVES###
#the regularized incomplete beta function, the student t and F curves are built on it
def beta_inc(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    #the continued fraction is only fast on one side, so flip the problem when x is on the other side
    if x > (a + 1) / (a + b + 2):
        return 1 - beta_inc(b, a, 1 - x)
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x))
    tiny = 1e-300
    c = 1.0
    d = 1 - (a + b) * x / (a + 1)
    if abs(d) < tiny:
        d = tiny
    d = 1 / d
    h = d
    for m in range(1, 1000):
        #every round of the continued fraction has an even step and an odd step
        for step in (m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)),
                     -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))):
            d = 1 + step * d
            if abs(d) < tiny:
                d = tiny
            c = 1 + step / c
            if abs(c) < tiny:
                c = tiny
            d = 1 / d
            delta = d * c
            h *= delta
        if abs(delta - 1) < 1e-15:
            break
    return front * h / a

#area to the right of a chi square value, worked out from the incomplete gamma function
def chi_square_p(value, freedom):
    a = freedom / 2
    x = value / 2
    if x <= 0:
        return 1.0
    front = math.exp(-x + a * math.log(x) - math.lgamma(a))
    #a series is accurate for small x, a continued fraction for large x
    if x < a + 1:
        term = total = 1 / a
        for n in range(1, 1000):
            term *= x / (a + n)
            total += term
            if abs(term) < abs(total) * 1e-15:
                break
        return 1 - front * total
    tiny = 1e-300
    b = x + 1 - a
    c = 1 / tiny
    d = 1 / b
    h = d
    for i in range(1, 1000):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        if abs(d) < tiny:
            d = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        d = 1 / d
        delta = d * c
        h *= delta
        if abs(delta - 1) < 1e-15:
            break
    return front * h

#area to the left of t under a student t curve
def t_cdf(t, freedom):
    tail = beta_inc(freedom / 2, 0.5, freedom / (freedom + t * t)) / 2
    return 1 - tail if t > 0 else tail

#area to the left of an F value
def f_cdf(value, d1, d2):
    if value <= 0:
        return 0.0
    return beta_inc(d1 / 2, d2 / 2, d1 * value / (d1 * value + d2))

#find where a rising curve reaches a target, by cutting the range in half over and over
def find_where(curve, target, low, high):
    for step in range(200):
        middle = (low + high) / 2
        if curve(middle) < target:
            low = middle
        else:
            high = middle
    return (low + high) / 2

def t_inv(p, freedom):
    return find_where(lambda t: t_cdf(t, freedom), p, -1e4, 1e4)

###STATISTICS###
def stat_describe(data):
    return (len(data), statistics.fmean(data), statistics.stdev(data), statistics.pstdev(data), statistics.median(data))

#five number summary with the quartiles most textbooks use (median of each half)
def stat_five(data):
    ordered = sorted(data)
    half = len(ordered) // 2
    q1 = statistics.median(ordered[:half])
    q3 = statistics.median(ordered[len(ordered) - half:])
    return (ordered[0], q1, statistics.median(ordered), q3, ordered[-1], q3 - q1)

def stat_confidence(mean, z, sigma, n):
    error = z * sigma / math.sqrt(n)
    return (mean - error, mean + error, error)

def stat_confidence_t(mean, s, n, confidence):
    critical = t_inv((1 + confidence) / 2, n - 1)
    error = critical * s / math.sqrt(n)
    return (mean - error, mean + error, error, critical)

def stat_proportion(p, z, n):
    error = z * math.sqrt(p * (1 - p) / n)
    return (p - error, p + error, error)

def stat_z_test(mean, mu, sigma, n):
    z = (mean - mu) / (sigma / math.sqrt(n))
    tail = 1 - statistics.NormalDist().cdf(abs(z))
    return (z, tail, 2 * tail)

def stat_t_test(mean, mu, s, n):
    t = (mean - mu) / (s / math.sqrt(n))
    tail = t_cdf(-abs(t), n - 1)
    return (t, n - 1, tail, 2 * tail)

#welch's test, it does not assume the two groups have the same spread
def stat_two_sample(mean1, s1, n1, mean2, s2, n2):
    v1, v2 = s1 * s1 / n1, s2 * s2 / n2
    t = (mean1 - mean2) / math.sqrt(v1 + v2)
    freedom = (v1 + v2) ** 2 / (v1 * v1 / (n1 - 1) + v2 * v2 / (n2 - 1))
    return (t, freedom, 2 * t_cdf(-abs(t), freedom))

def stat_two_proportions(x1, n1, x2, n2):
    p1, p2, pooled = x1 / n1, x2 / n2, (x1 + x2) / (n1 + n2)
    z = (p1 - p2) / math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    return (z, 2 * (1 - statistics.NormalDist().cdf(abs(z))), pooled)

def stat_t_probability(t, freedom):
    return (t_cdf(t, freedom), 1 - t_cdf(t, freedom), 2 * t_cdf(-abs(t), freedom))

def stat_chi_probability(value, freedom):
    return (chi_square_p(value, freedom), 1 - chi_square_p(value, freedom))

def stat_chi_critical(alpha, freedom):
    return find_where(lambda v: 1 - chi_square_p(v, freedom), 1 - alpha, 0.0, 1e5)

def stat_goodness(observed, expected):
    value = math.fsum((o - e) ** 2 / e for o, e in zip(observed, expected))
    return (value, len(observed) - 1, chi_square_p(value, len(observed) - 1))

#one way analysis of variance, the groups are typed with ; between them
def stat_anova(groups):
    everything = [x for group in groups for x in group]
    grand = statistics.fmean(everything)
    between = math.fsum(len(g) * (statistics.fmean(g) - grand) ** 2 for g in groups)
    within = math.fsum((x - statistics.fmean(g)) ** 2 for g in groups for x in g)
    d1, d2 = len(groups) - 1, len(everything) - len(groups)
    f = (between / d1) / (within / d2)
    return (f, d1, d2, 1 - f_cdf(f, d1, d2))

def stat_binomial(n, k, p):
    n, k = round(n), round(k)
    #probability of exactly i successes
    def exactly(i):
        return math.comb(n, i) * p ** i * (1 - p) ** (n - i)
    return (exactly(k), math.fsum(exactly(i) for i in range(k + 1)), math.fsum(exactly(i) for i in range(k, n + 1)))

def stat_poisson(lam, k):
    k = round(k)
    def exactly(i):
        return lam ** i * math.exp(-lam) / math.factorial(i)
    return (exactly(k), math.fsum(exactly(i) for i in range(k + 1)))

def stat_normal(a, b, mu, sigma):
    curve = statistics.NormalDist(mu, sigma)
    return curve.cdf(b) - curve.cdf(a)

def stat_regression(x, y):
    slope, intercept = statistics.linear_regression(x, y)
    r = statistics.correlation(x, y)
    return (r, r * r, slope, intercept)

def stat_expected(x, p):
    mean = math.fsum(value * chance for value, chance in zip(x, p))
    variance = math.fsum((value - mean) ** 2 * chance for value, chance in zip(x, p))
    return (mean, variance, math.sqrt(variance))

###PROBABILITY###
def prob_bayes(prior, likelihood, false_alarm):
    evidence = likelihood * prior + false_alarm * (1 - prior)
    return (likelihood * prior / evidence, evidence)

def prob_two_events(pa, pb, both):
    return (pa + pb - both, both / pb, both / pa, "yes" if abs(both - pa * pb) < 1e-9 else "no")

def prob_geometric(p, k):
    return ((1 - p) ** (k - 1) * p, 1 - (1 - p) ** k, 1 / p, (1 - p) / p ** 2)

def prob_negative_binomial(r, p, k):
    r, k = round(r), round(k)
    return (math.comb(k - 1, r - 1) * p ** r * (1 - p) ** (k - r), r / p, r * (1 - p) / p ** 2)

def prob_hypergeometric(total, good, draws, k):
    total, good, draws, k = round(total), round(good), round(draws), round(k)
    def exactly(i):
        return math.comb(good, i) * math.comb(total - good, draws - i) / math.comb(total, draws)
    return (exactly(k), math.fsum(exactly(i) for i in range(k + 1)), draws * good / total)

def prob_uniform(a, b, c, d):
    return ((min(d, b) - max(c, a)) / (b - a), (a + b) / 2, (b - a) ** 2 / 12)

def prob_exponential(lam, a, b):
    return (math.exp(-lam * a) - math.exp(-lam * b), 1 / lam, 1 / lam)

#normal curve standing in for a binomial, with the half step continuity correction
def prob_normal_approx(n, p, k):
    mu, sigma = n * p, math.sqrt(n * p * (1 - p))
    curve = statistics.NormalDist(mu, sigma)
    return (curve.cdf(k + 0.5), 1 - curve.cdf(k - 0.5), mu, sigma)

def prob_covariance(x, y):
    return (statistics.covariance(x, y), statistics.correlation(x, y))

def prob_sum(a, sigma_x, b, sigma_y, rho):
    variance = (a * sigma_x) ** 2 + (b * sigma_y) ** 2 + 2 * a * b * rho * sigma_x * sigma_y
    return (variance, math.sqrt(variance))

def prob_clt(mu, sigma, n, a, b):
    curve = statistics.NormalDist(mu, sigma / math.sqrt(n))
    return (sigma / math.sqrt(n), curve.cdf(b) - curve.cdf(a))

###ALGEBRA###
def alg_quadratic(a, b, c):
    disc = b * b - 4 * a * c
    if disc >= 0:
        return ((-b + math.sqrt(disc)) / (2 * a), (-b - math.sqrt(disc)) / (2 * a))
    #a negative discriminant gives two complex roots
    real = -b / (2 * a)
    imag = abs(math.sqrt(-disc) / (2 * a))
    return (f"{show_number(real, 6)} + {show_number(imag, 6)}i", f"{show_number(real, 6)} - {show_number(imag, 6)}i")

def alg_line(x1, y1, x2, y2):
    slope = (y2 - y1) / (x2 - x1)
    return (slope, y1 - slope * x1)

def alg_arithmetic(a1, d, n):
    return (a1 + (n - 1) * d, n / 2 * (2 * a1 + (n - 1) * d))

def alg_geometric(a1, r, n):
    return (a1 * r ** (n - 1), a1 * (1 - r ** n) / (1 - r))

#solve two equations with two unknowns using cramer's rule
def alg_system(a1, b1, c1, a2, b2, c2):
    det = a1 * b2 - a2 * b1
    return ((c1 * b2 - c2 * b1) / det, (a1 * c2 - a2 * c1) / det)

def alg_square(a, b, c):
    h, k = -b / (2 * a), c - b * b / (4 * a)
    inside = "x" if h == 0 else f"x {'-' if h > 0 else '+'} {show_number(abs(h), 6)}"
    return (f"{show_number(a, 6)}·({inside})² {'+' if k >= 0 else '-'} {show_number(abs(k), 6)}", h, k)

#show a list of exact answers, and their decimal values when those say something more
def show_answers(answers):
    sp = need_sympy()
    exact = ",  ".join(sym_show(tidy(a)) for a in answers)
    decimals = []
    for a in answers:
        try:
            decimals.append(show_complex(complex(sp.N(a))))
        except (TypeError, ValueError):
            decimals.append(sym_show(a))
    return (exact, ",  ".join(decimals))

#solve left = right for x, exactly when sympy can and by number crunching when it can't
def alg_solve(left, right):
    sp = need_sympy()
    x = sym("x")
    try:
        answers = sp.solve(sp.Eq(left, right), x)
    except NotImplementedError:
        answers = [sp.nsolve(left - right, x, 1)]
    if not answers:
        return ("no real solution found", "")
    return show_answers(answers)

#every root of a polynomial, the complex ones too
def alg_roots(expr):
    sp = need_sympy()
    return ",  ".join(show_complex(complex(root)) for root in sp.Poly(expr, sym("x")).nroots())

def alg_divide(top, bottom):
    quotient, remainder = need_sympy().div(top, bottom, sym("x"))
    return (sym_show(quotient), sym_show(remainder))

###GEOMETRY###
def geo_heron(a, b, c):
    half = (a + b + c) / 2
    return math.sqrt(half * (half - a) * (half - b) * (half - c))

def geo_cone(r, h):
    slant = math.hypot(r, h)
    return (math.pi * r * r * h / 3, math.pi * r * (r + slant), slant)

def geo_sector(r, angle):
    theta = to_radians(angle)
    return (r * theta, r * r * theta / 2)

def geo_polygon(n, side):
    return (n * side * side / (4 * math.tan(math.pi / n)), n * side, (n - 2) * 180 / n)

def geo_ellipse(a, b):
    #ramanujan's formula for the distance around, there is no exact one
    around = math.pi * (3 * (a + b) - math.sqrt((3 * a + b) * (a + 3 * b)))
    return (math.pi * a * b, around, math.sqrt(abs(a * a - b * b)) / max(a, b))

###TRIGONOMETRY###
def trig_right(a, b):
    return (math.hypot(a, b), from_radians(math.atan2(a, b)), from_radians(math.atan2(b, a)))

def trig_to_polar(x, y):
    return (math.hypot(x, y), from_radians(math.atan2(y, x)))

def trig_wave(a, b):
    #one full turn is 360 in degree mode and 2π in radian mode
    return (abs(a), from_radians(2 * math.pi) / abs(b))

def trig_all(angle):
    s, c = calc_sin(angle), calc_cos(angle)
    def safe(top, bottom):
        return "undefined" if abs(bottom) < 1e-12 else top / bottom
    return (s, c, safe(s, c), safe(1, s), safe(1, c), safe(c, s))

###CALCULUS###
#slope of f at a, five point method
def calc_derivative(f, a):
    h = 1e-3 * abs(a) if a != 0 else 1e-3
    return (-f(a + 2 * h) + 8 * f(a + h) - 8 * f(a - h) + f(a - 2 * h)) / (12 * h)

def calc_second_derivative(f, a):
    h = 1e-2 * abs(a) if a != 0 else 1e-2
    return (-f(a + 2 * h) + 16 * f(a + h) - 30 * f(a) + 16 * f(a - h) - f(a - 2 * h)) / (12 * h * h)

#area under f from a to b using simpson's rule with 1000 slices
def calc_integral(f, a, b):
    slices = 1000
    h = (b - a) / slices
    total = f(a) + f(b)
    for i in range(1, slices):
        total += (4 if i % 2 else 2) * f(a + i * h)
    return total * h / 3

def calc_tangent(f, a):
    slope = calc_derivative(f, a)
    return (slope, f(a) - slope * a)

def calc_riemann(f, a, b, n):
    n = round(n)
    dx = (b - a) / n
    left = math.fsum(f(a + i * dx) for i in range(n)) * dx
    right = math.fsum(f(a + (i + 1) * dx) for i in range(n)) * dx
    middle = math.fsum(f(a + (i + 0.5) * dx) for i in range(n)) * dx
    return (left, right, middle)

#look at f just to the left and just to the right of a
def calc_limit(f, a):
    return (float(f"{f(a - 1e-6):.6g}"), float(f"{f(a + 1e-6):.6g}"))

#newton's method, start at the guess and follow the tangent line down to zero
def calc_newton(f, x):
    for step in range(100):
        new_x = x - f(x) / calc_derivative(f, x)
        if abs(new_x - x) < 1e-12:
            return new_x
        x = new_x
    raise ValueError("did not settle on a root")

#the exact versions, these hand back a formula instead of a number
def calc_exact_derivative(f):
    sp = need_sympy()
    return sym_show(sp.simplify(sp.diff(f, sym("x"))))

def calc_exact_nth(f, n):
    sp = need_sympy()
    return sym_show(sp.simplify(sp.diff(f, sym("x"), round(n))))

def calc_exact_limit(f, a):
    sp = need_sympy()
    x = sym("x")
    #at infinity there is only one side to come from
    if a in (sp.oo, -sp.oo):
        answer = sym_and_decimal(sp.limit(f, x, a))
        return (answer, "", "")
    left, right = sp.limit(f, x, a, "-"), sp.limit(f, x, a, "+")
    return (sym_and_decimal(left) if left == right else "does not exist", sym_show(left), sym_show(right))

def calc_antiderivative(f):
    sp = need_sympy()
    answer = sp.integrate(f, sym("x"))
    if answer.has(sp.Integral):
        return "no closed form found"
    return sym_show(answer) + " + C"

#where the slope is zero, and whether each spot is a high point or a low point
def calc_critical(f):
    sp = need_sympy()
    x = sym("x")
    first, second = sp.diff(f, x), sp.diff(f, x, 2)
    lines = []
    for point in sp.solve(first, x):
        if point.is_real is False:
            continue
        bend = second.subs(x, point)
        kind = "local min" if bend.is_positive else "local max" if bend.is_negative else "second derivative test fails"
        lines.append(f"x = {sym_show(tidy(point))}:  f = {sym_show(tidy(sp.simplify(f.subs(x, point))))},  {kind}")
    return "\n".join(lines) if lines else "none found"

def calc_implicit(expr):
    sp = need_sympy()
    return sym_show(sp.simplify(-sp.diff(expr, sym("x")) / sp.diff(expr, sym("y"))))

def calc_linear(f, a):
    sp = need_sympy()
    x = sym("x")
    return sym_show(sp.expand(f.subs(x, a) + sp.diff(f, x).subs(x, a) * (x - a)))

###CALCULUS II###
def c2_definite(f, a, b):
    sp = need_sympy()
    x = sym("x")
    answer = sp.integrate(f, (x, a, b))
    #when there is no formula for the answer, fall back to working the number out
    if answer.has(sp.Integral):
        return "≈ " + show_number(float(sp.N(sp.Integral(f, (x, a, b)))), 10)
    return sym_and_decimal(sp.simplify(answer))

def c2_rules(f, a, b, n):
    n = round(n)
    h = (b - a) / n
    trapezoid = h * (f(a) / 2 + math.fsum(f(a + i * h) for i in range(1, n)) + f(b) / 2)
    middle = h * math.fsum(f(a + (i + 0.5) * h) for i in range(n))
    if n % 2:
        return (trapezoid, middle, "needs an even n")
    simpson = h / 3 * (f(a) + f(b) + math.fsum((4 if i % 2 else 2) * f(a + i * h) for i in range(1, n)))
    return (trapezoid, middle, simpson)

def c2_partial_fractions(expr):
    return sym_show(need_sympy().apart(expr, sym("x")))

def c2_sequence_limit(expr):
    sp = need_sympy()
    return sym_and_decimal(sp.limit(expr, sym("n"), sp.oo))

def c2_partial_sum(term, start, end):
    return math.fsum(term(i) for i in range(round(start), round(end) + 1))

def c2_series_sum(expr, start):
    sp = need_sympy()
    n = sym("n")
    total = sp.summation(expr, (n, start, sp.oo))
    try:
        verdict = "converges" if sp.Sum(expr, (n, start, sp.oo)).is_convergent() else "diverges"
    except (NotImplementedError, TypeError, ValueError):
        verdict = "could not decide"
    if total.has(sp.Sum):
        return ("no closed form found", verdict)
    return (sym_and_decimal(total), verdict)

def c2_geometric(a, r):
    if abs(r) >= 1:
        return "diverges, it needs |r| < 1"
    return a / (1 - r)

def c2_ratio(expr):
    sp = need_sympy()
    n = sym("n")
    limit = sp.limit(sp.Abs(sp.simplify(expr.subs(n, n + 1) / expr)), n, sp.oo)
    verdict = "converges absolutely" if limit < 1 else "diverges" if limit > 1 else "the test can't tell"
    return (sym_and_decimal(limit), verdict)

def c2_radius(expr):
    sp = need_sympy()
    n = sym("n")
    return sym_and_decimal(sp.limit(sp.Abs(sp.simplify(expr / expr.subs(n, n + 1))), n, sp.oo))

def c2_taylor(f, a, degree):
    sp = need_sympy()
    return sp.series(f, sym("x"), a, round(degree) + 1).removeO()

def c2_param_length(xt, yt, a, b):
    return calc_integral(lambda t: math.hypot(calc_derivative(xt, t), calc_derivative(yt, t)), a, b)

def c2_polar(r, a, b):
    return (calc_integral(lambda t: r(t) ** 2 / 2, a, b),
            calc_integral(lambda t: math.hypot(r(t), calc_derivative(r, t)), a, b))

def c2_surface(f, a, b):
    return 2 * math.pi * calc_integral(lambda x: abs(f(x)) * math.sqrt(1 + calc_derivative(f, x) ** 2), a, b)

###CALCULUS III###
#vectors are typed as lists, a 2D vector gets a zero added so the 3D formulas work on it too
def three(vector):
    return list(vector) + [0.0] * (3 - len(vector))

def length(vector):
    return math.sqrt(math.fsum(v * v for v in vector))

def dot(u, v):
    return math.fsum(a * b for a, b in zip(u, v))

def cross(u, v):
    u, v = three(u), three(v)
    return [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]

def show_vector(vector, digits=6):
    return "(" + ", ".join(show_number(v, digits) for v in vector) + ")"

def c3_dot(u, v):
    return (dot(u, v), length(u), length(v), from_radians(math.acos(dot(u, v) / (length(u) * length(v)))))

def c3_cross(u, v):
    result = cross(u, v)
    return (show_vector(result), length(result))

def c3_unit(u):
    return (length(u), show_vector([a / length(u) for a in u]))

def c3_projection(u, v):
    scale = dot(u, v) / dot(v, v)
    return (dot(u, v) / length(v), show_vector([scale * a for a in v]))

def c3_triple(u, v, w):
    value = dot(three(u), cross(v, w))
    return (value, abs(value))

def c3_plane(p, q, r):
    normal = cross([b - a for a, b in zip(p, q)], [b - a for a, b in zip(p, r)])
    d = dot(normal, three(p))
    return (show_vector(normal), f"{show_number(normal[0], 6)}·x + {show_number(normal[1], 6)}·y + {show_number(normal[2], 6)}·z = {show_number(d, 6)}")

def c3_point_plane(point, plane):
    return abs(dot(plane[:3], point) - plane[3]) / length(plane[:3])

def c3_partials(f):
    sp = need_sympy()
    return tuple(sym_show(sp.simplify(sp.diff(f, sym(name)))) for name in "xyz")

#the second derivative test for a function of x and y
def c3_second(f, a, b):
    sp = need_sympy()
    x, y = sym("x"), sym("y")
    at = {x: a, y: b}
    fxx, fyy, fxy = (sp.diff(f, x, 2).subs(at), sp.diff(f, y, 2).subs(at), sp.diff(f, x, y).subs(at))
    d = fxx * fyy - fxy ** 2
    if d > 0:
        kind = "local min" if fxx > 0 else "local max"
    else:
        kind = "saddle point" if d < 0 else "test can't tell"
    return (sym_show(fxx), sym_show(fyy), sym_show(fxy), sym_show(d), kind)

def c3_gradient(f, point, direction):
    sp = need_sympy()
    names = "xyz"[:len(point)]
    at = {sym(name): value for name, value in zip(names, point)}
    gradient = [float(sp.diff(f, sym(name)).subs(at)) for name in names]
    unit = [d / length(direction) for d in direction]
    return (show_vector(gradient), length(gradient), dot(gradient, unit))

def c3_tangent_plane(f, a, b):
    sp = need_sympy()
    x, y = sym("x"), sym("y")
    at = {x: a, y: b}
    plane = f.subs(at) + sp.diff(f, x).subs(at) * (x - a) + sp.diff(f, y).subs(at) * (y - b)
    return "z = " + sym_show(sp.expand(plane))

#every spot where both slopes are zero, with the second derivative test run on each
def c3_critical(f):
    sp = need_sympy()
    x, y = sym("x"), sym("y")
    lines = []
    for point in sp.solve([sp.diff(f, x), sp.diff(f, y)], [x, y], dict=True):
        if x not in point or y not in point:
            continue
        kind = c3_second(f, point[x], point[y])[4]
        lines.append(f"({sym_show(tidy(point[x]))}, {sym_show(tidy(point[y]))}):  f = {sym_show(tidy(sp.simplify(f.subs(point))))},  {kind}")
    return "\n".join(lines) if lines else "none found"

#an exact integral, or its decimal value when there is no formula for it
def exact_integral(expr, *ranges):
    sp = need_sympy()
    answer = sp.integrate(expr, *ranges)
    if answer.has(sp.Integral):
        return "≈ " + show_number(float(sp.N(sp.Integral(expr, *ranges))), 10)
    return sym_and_decimal(sp.simplify(answer))

def c3_double(f, y1, y2, x1, x2):
    return exact_integral(f, (sym("y"), y1, y2), (sym("x"), x1, x2))

def c3_triple_integral(f, z1, z2, y1, y2, x1, x2):
    return exact_integral(f, (sym("z"), z1, z2), (sym("y"), y1, y2), (sym("x"), x1, x2))

def c3_polar_integral(f, r1, r2, t1, t2):
    return exact_integral(f * sym("r"), (sym("r"), r1, r2), (sym("t"), t1, t2))

#fields and curves are typed as parts with ; between them, a missing third part counts as zero
def three_parts(parts):
    return list(parts) + [need_sympy().Integer(0)] * (3 - len(parts))

def c3_div_curl(field):
    sp = need_sympy()
    x, y, z = sym("x"), sym("y"), sym("z")
    p, q, r = three_parts(field)
    divergence = sp.diff(p, x) + sp.diff(q, y) + sp.diff(r, z)
    curl = [sp.diff(r, y) - sp.diff(q, z), sp.diff(p, z) - sp.diff(r, x), sp.diff(q, x) - sp.diff(p, y)]
    return (sym_show(sp.simplify(divergence)), "(" + ", ".join(sym_show(sp.simplify(c)) for c in curl) + ")")

def c3_line_integral(field, curve, a, b):
    sp = need_sympy()
    t = sym("t")
    path = three_parts(curve)
    on_path = dict(zip((sym("x"), sym("y"), sym("z")), path))
    work = sum(part.subs(on_path) * sp.diff(step, t) for part, step in zip(three_parts(field), path))
    return exact_integral(sp.simplify(work), (t, a, b))

def c3_curve_length(curve, a, b):
    sp = need_sympy()
    t = sym("t")
    speed = sp.lambdify(t, sp.sqrt(sum(sp.diff(part, t) ** 2 for part in curve)), "math")
    return calc_integral(speed, float(a), float(b))

def c3_curvature(curve, moment):
    sp = need_sympy()
    t = sym("t")
    path = three_parts(curve)
    velocity = [float(sp.diff(part, t).subs(t, moment)) for part in path]
    acceleration = [float(sp.diff(part, t, 2).subs(t, moment)) for part in path]
    return (length(cross(velocity, acceleration)) / length(velocity) ** 3, length(velocity))

def c3_to_cylindrical(x, y, z):
    return (math.hypot(x, y), from_radians(math.atan2(y, x)), z)

def c3_to_spherical(x, y, z):
    rho = math.sqrt(x * x + y * y + z * z)
    return (rho, from_radians(math.atan2(y, x)), from_radians(math.acos(z / rho)))

def c3_from_spherical(rho, theta, phi):
    return (rho * calc_sin(phi) * calc_cos(theta), rho * calc_sin(phi) * calc_sin(theta), rho * calc_cos(phi))

def c3_jacobian(parts):
    sp = need_sympy()
    u, v = sym("u"), sym("v")
    matrix = sp.Matrix([[sp.diff(part, u), sp.diff(part, v)] for part in parts])
    return sym_show(sp.simplify(matrix.det()))

###LINEAR ALGEBRA###
def la_determinant(a):
    return sym_and_decimal(a.det())

def la_inverse(a):
    if a.det() == 0:
        return "none, the matrix is singular (det = 0)"
    return show_matrix(a.inv())

def la_rref(a):
    reduced, pivots = a.rref()
    return (show_matrix(reduced), len(pivots), ", ".join(str(p + 1) for p in pivots))

#b can be typed as a column (1;2;3) or as a row (1,2,3)
def as_column(b):
    return b.T if b.rows == 1 else b

def la_solve(a, b):
    sp = need_sympy()
    unknowns = sp.symbols(f"x1:{a.cols + 1}")
    answers = sp.linsolve((a, as_column(b)), *unknowns)
    if not answers:
        return "no solution, the system is inconsistent"
    answer = list(answers)[0]
    text = "\n".join(f"x{i + 1} = {sym_show(value)}" for i, value in enumerate(answer))
    if any(value.free_symbols for value in answer):
        text += "\n(infinitely many, the x's left on the right are free)"
    return text

def la_eigen(a):
    sp = need_sympy()
    lam = sp.Symbol("λ")
    values = a.eigenvals()
    lines = []
    #exact answers when they are short enough to read
    if all(len(sp.sstr(value)) <= 40 for value in values):
        for value, count, vectors in a.eigenvects():
            shown = "  ".join("(" + ", ".join(sym_show(sp.simplify(e)) for e in vector) + ")" for vector in vectors)
            lines.append(f"λ = {sym_show(value)}  (×{count}):  {shown}")
        return "\n".join(lines)
    #otherwise fall back to decimals
    import mpmath
    numbers, vectors = mpmath.eig(mpmath.matrix(a.evalf().tolist()))
    for i, value in enumerate(numbers):
        column = [complex(vectors[r, i]) for r in range(a.rows)]
        biggest = max(column, key=abs)
        lines.append(f"λ ≈ {show_complex(complex(value))}:  (" + ", ".join(show_complex(c / biggest, 4) for c in column) + ")")
    return "\n".join(lines)

def la_char_poly(a):
    sp = need_sympy()
    return sym_show(a.charpoly(sp.Symbol("λ")).as_expr())

def show_basis(vectors):
    if not vectors:
        return "only the zero vector"
    return "\n".join("(" + ", ".join(sym_show(e) for e in vector) + ")" for vector in vectors)

def la_spaces(a):
    return (show_basis(a.nullspace()), show_basis(a.columnspace()), a.rank(), a.cols - a.rank())

def la_diagonalize(a):
    sp = need_sympy()
    try:
        p, d = a.diagonalize()
    except sp.matrices.exceptions.MatrixError:
        return ("not diagonalizable", "")
    return (show_matrix(p), show_matrix(d))

#the rows of the matrix are the vectors to straighten out
def la_gram_schmidt(a):
    sp = need_sympy()
    rows = [a.row(i) for i in range(a.rows)]
    return "\n".join("(" + ", ".join(sym_show(sp.simplify(e)) for e in row) + ")" for row in sp.GramSchmidt(rows, True))

def la_least_squares(a, b):
    b = as_column(b)
    answer = (a.T * a).inv() * a.T * b
    return ("\n".join(f"x{i + 1} = {sym_and_decimal(value)}" for i, value in enumerate(answer)),
            fnum((a * answer - b).norm()))

def la_independent(a):
    rank = a.rank()
    return (rank, "independent" if rank == a.rows else f"dependent, only {rank} of the {a.rows} are independent")

def la_norms(a):
    def row_sum(m):
        return max(sum(abs(fnum(e)) for e in m.row(i)) for i in range(m.rows))
    frobenius = math.sqrt(sum(fnum(e) ** 2 for e in a))
    if a.rows != a.cols or a.det() == 0:
        return (frobenius, row_sum(a), "no inverse")
    return (frobenius, row_sum(a), row_sum(a) * row_sum(a.inv()))

###DIFFERENTIAL EQUATIONS###
#show a solved equation the way a textbook writes it
def show_solution(solution):
    if isinstance(solution, (list, tuple)):
        return "\n".join(show_solution(one) for one in solution)
    text = f"{sym_show(solution.lhs)} = {sym_show(solution.rhs)}"
    return text.replace("y(x)", "y")

#the equation y' = f(x, y) written for sympy
def first_order(f):
    sp = need_sympy()
    x = sym("x")
    y_of_x = sp.Function("y")(x)
    return sp.Eq(y_of_x.diff(x), f.subs(sym("y"), y_of_x)), y_of_x

def de_first(f):
    sp = need_sympy()
    equation, y_of_x = first_order(f)
    return (show_solution(sp.dsolve(equation, y_of_x)), sp.classify_ode(equation, y_of_x)[0].replace("_", " "))

def de_first_ivp(f, x0, y0):
    sp = need_sympy()
    equation, y_of_x = first_order(f)
    return show_solution(sp.dsolve(equation, y_of_x, ics={y_of_x.subs(sym("x"), x0): y0}))

#the equation a·y'' + b·y' + c·y = g(x) written for sympy
def second_order(a, b, c, g):
    sp = need_sympy()
    x = sym("x")
    y_of_x = sp.Function("y")(x)
    return sp.Eq(a * y_of_x.diff(x, 2) + b * y_of_x.diff(x) + c * y_of_x, g), y_of_x

def de_second(a, b, c, g):
    sp = need_sympy()
    equation, y_of_x = second_order(a, b, c, g)
    return show_solution(sp.dsolve(equation, y_of_x))

def de_second_ivp(a, b, c, g, x0, y0, slope):
    sp = need_sympy()
    x = sym("x")
    equation, y_of_x = second_order(a, b, c, g)
    starts = {y_of_x.subs(x, x0): y0, y_of_x.diff(x).subs(x, x0): slope}
    return show_solution(sp.dsolve(equation, y_of_x, ics=starts))

def de_characteristic(a, b, c):
    disc = b * b - 4 * a * c
    if disc > 0:
        r1, r2 = (-b + math.sqrt(disc)) / (2 * a), (-b - math.sqrt(disc)) / (2 * a)
        return (show_list([r1, r2]), f"y = C1·e^({show_number(r1, 6)}·x) + C2·e^({show_number(r2, 6)}·x)")
    if disc == 0:
        r = -b / (2 * a)
        return (show_number(r, 6) + "  (repeated)", f"y = (C1 + C2·x)·e^({show_number(r, 6)}·x)")
    real, imag = -b / (2 * a), math.sqrt(-disc) / (2 * abs(a))
    return (f"{show_number(real, 6)} ± {show_number(imag, 6)}i",
            f"y = e^({show_number(real, 6)}·x)·(C1·cos({show_number(imag, 6)}·x) + C2·sin({show_number(imag, 6)}·x))")

#step y' = f(x, y) forward three ways so they can be compared
def de_numeric(f, x0, y0, h, steps):
    steps = round(steps)
    x, euler, heun, rk4 = x0, y0, y0, y0
    for step in range(steps):
        euler_next = euler + h * f(x, euler)
        guess = heun + h * f(x, heun)
        heun_next = heun + h / 2 * (f(x, heun) + f(x + h, guess))
        k1 = f(x, rk4)
        k2 = f(x + h / 2, rk4 + h / 2 * k1)
        k3 = f(x + h / 2, rk4 + h / 2 * k2)
        k4 = f(x + h, rk4 + h * k3)
        euler, heun, rk4, x = euler_next, heun_next, rk4 + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4), x + h
    return (x, euler, heun, rk4)

def de_integrating_factor(p):
    sp = need_sympy()
    return sym_show(sp.simplify(sp.exp(sp.integrate(p, sym("x")))))

def de_exact(m, n):
    sp = need_sympy()
    x, y = sym("x"), sym("y")
    my, nx = sp.simplify(sp.diff(m, y)), sp.simplify(sp.diff(n, x))
    if sp.simplify(my - nx) != 0:
        return (sym_show(my), sym_show(nx), "not exact", "")
    potential = sp.integrate(m, x)
    potential += sp.integrate(sp.simplify(n - sp.diff(potential, y)), y)
    return (sym_show(my), sym_show(nx), "exact", sym_show(sp.simplify(potential)) + " = C")

def de_wronskian(functions):
    sp = need_sympy()
    value = sp.simplify(sp.wronskian(functions, sym("x")))
    return (sym_show(value), "independent" if value != 0 else "dependent")

def de_laplace(f):
    sp = need_sympy()
    time = sp.Symbol("t", positive=True)
    return sym_show(sp.simplify(sp.laplace_transform(f.subs(sym("t"), time), time, sym("s"), noconds=True)))

def de_inverse_laplace(f):
    sp = need_sympy()
    time = sp.Symbol("t", positive=True)
    return sym_show(sp.simplify(sp.inverse_laplace_transform(f, sym("s"), time).subs(sp.Heaviside(time), 1)))

#the kind of rest point a 2 by 2 linear system has
def de_system(a, b, c, d):
    trace, det = a + d, a * d - b * c
    disc = trace * trace - 4 * det
    if disc >= 0:
        values = show_list([(trace + math.sqrt(disc)) / 2, (trace - math.sqrt(disc)) / 2])
    else:
        values = f"{show_number(trace / 2, 6)} ± {show_number(math.sqrt(-disc) / 2, 6)}i"
    if det < 0:
        kind = "saddle point (unstable)"
    elif det == 0:
        kind = "not isolated, det = 0"
    elif disc < 0:
        kind = "center (stable, not attracting)" if trace == 0 else "spiral sink (stable)" if trace < 0 else "spiral source (unstable)"
    else:
        kind = "node sink (stable)" if trace < 0 else "node source (unstable)"
    return (values, trace, det, kind)

def de_growth(y0, k, t):
    return (y0 * math.exp(k * t), math.log(2) / abs(k))

def de_rate(y0, y1, t):
    k = math.log(y1 / y0) / t
    return (k, math.log(2) / abs(k))

def de_logistic(capacity, p0, r, t):
    return capacity / (1 + (capacity - p0) / p0 * math.exp(-r * t))

def de_spring(m, c, k):
    natural, ratio = math.sqrt(k / m), c / (2 * math.sqrt(m * k))
    kind = "undamped" if c == 0 else "underdamped" if ratio < 1 else "critically damped" if ratio == 1 else "overdamped"
    return (natural, ratio, kind, natural * math.sqrt(1 - ratio ** 2) if ratio < 1 else "does not oscillate")

#the first few terms of the fourier series of f on the interval from -L to L
def de_fourier(f, half, terms):
    sp = need_sympy()
    x = sym("x")
    series = sp.integrate(f, (x, -half, half)) / (2 * half)
    for n in range(1, round(terms) + 1):
        wave = n * sp.pi * x / half
        series += sp.integrate(f * sp.cos(wave), (x, -half, half)) / half * sp.cos(wave)
        series += sp.integrate(f * sp.sin(wave), (x, -half, half)) / half * sp.sin(wave)
    return sym_show(sp.simplify(series))

###DISCRETE MATH AND NUMBER THEORY###
#gcd together with the x and y that make a·x + b·y = gcd
def extended_gcd(a, b):
    if b == 0:
        return (a, 1, 0)
    g, x, y = extended_gcd(b, a % b)
    return (g, y, x - (a // b) * y)

def whole(value):
    if abs(value - round(value)) > 1e-9:
        raise ValueError("needs a whole number")
    return round(value)

def disc_gcd(a, b):
    a, b = whole(a), whole(b)
    g, x, y = extended_gcd(a, b)
    return (g, abs(a * b) // g, f"{a}·({x}) + {b}·({y}) = {g}")

def disc_mod(a, n):
    a, n = whole(a), whole(n)
    return (a % n, a // n)

def mod_inverse(a, n):
    g, x, y = extended_gcd(a % n, n)
    if g != 1:
        raise ValueError("no inverse")
    return x % n

def disc_inverse(a, n):
    a, n = whole(a), whole(n)
    if math.gcd(a, n) != 1:
        return f"none, gcd({a}, {n}) is not 1"
    return mod_inverse(a, n)

def disc_power(a, k, n):
    return pow(whole(a), whole(k), whole(n))

DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"

def disc_base(text, old, new):
    old, new = whole(old), whole(new)
    value = int(text.strip().lower(), old)
    if value == 0:
        return ("0", 0)
    digits, left = "", abs(value)
    while left:
        digits = DIGITS[left % new] + digits
        left //= new
    return (("-" if value < 0 else "") + digits.upper(), value)

def disc_counting(n, k):
    n, k = whole(n), whole(k)
    return (math.perm(n, k), math.comb(n, k), n ** k, math.comb(n + k - 1, k))

def disc_multinomial(counts):
    counts = [whole(c) for c in counts]
    ways = math.factorial(sum(counts))
    for c in counts:
        ways //= math.factorial(c)
    return ways

def disc_derangements(n):
    n = whole(n)
    return sum((-1) ** i * math.factorial(n) // math.factorial(i) for i in range(n + 1))

def disc_fibonacci(n):
    a, b = 0, 1
    for step in range(whole(n)):
        a, b = b, a + b
    return a

def disc_sums(n):
    n = whole(n)
    return (n * (n + 1) // 2, n * (n + 1) * (2 * n + 1) // 6, (n * (n + 1) // 2) ** 2)

#a recurrence where each term is p times the one before plus q times the one before that
def disc_recurrence(p, q, a0, a1, n):
    before, now = a0, a1
    for step in range(whole(n) - 1):
        before, now = now, p * now + q * before
    disc = p * p + 4 * q
    if disc >= 0:
        roots = show_list([(p + math.sqrt(disc)) / 2, (p - math.sqrt(disc)) / 2])
    else:
        roots = f"{show_number(p / 2, 6)} ± {show_number(math.sqrt(-disc) / 2, 6)}i"
    return (a0 if whole(n) == 0 else now, roots)

#build a truth table for a statement like (p and q) -> not r
def disc_truth(text):
    words = re.findall(r"<->|->|[()~!&|]|[a-zA-Z]+", text)
    if "".join(words) != re.sub(r"\s+", "", text):
        raise ValueError("unknown symbol")
    swaps = {"~": "not", "!": "not", "&": "and", "|": "or", "implies": "->", "iff": "<->"}
    tokens = [swaps.get(word.lower(), word.lower()) for word in words]
    letters = sorted({t for t in tokens if len(t) == 1 and t.isalpha()})
    if not letters or len(letters) > 5:
        raise ValueError("use one to five single letters")
    spot = [0]
    def peek():
        return tokens[spot[0]] if spot[0] < len(tokens) else None
    def take():
        spot[0] += 1
        return tokens[spot[0] - 1]
    #each level of the statement, from the loosest connective down to a single letter
    def read_iff(row):
        value = read_implies(row)
        while peek() == "<->":
            take()
            value = value == read_implies(row)
        return value
    def read_implies(row):
        value = read_or(row)
        if peek() == "->":
            take()
            after = read_implies(row)
            return (not value) or after
        return value
    def read_or(row):
        value = read_and(row)
        while peek() in ("or", "xor"):
            if take() == "or":
                after = read_and(row)
                value = value or after
            else:
                value = value != read_and(row)
        return value
    def read_and(row):
        value = read_not(row)
        while peek() == "and":
            take()
            after = read_not(row)
            value = value and after
        return value
    def read_not(row):
        if peek() == "not":
            take()
            return not read_not(row)
        token = take()
        if token == "(":
            value = read_iff(row)
            if take() != ")":
                raise ValueError("missing )")
            return value
        if token in row:
            return row[token]
        raise ValueError("unexpected word")
    lines, results = ["  ".join(letters) + "  |  result"], []
    for values in itertools.product([True, False], repeat=len(letters)):
        spot[0] = 0
        row = dict(zip(letters, values))
        result = read_iff(row)
        if spot[0] != len(tokens):
            raise ValueError("could not read the statement")
        results.append(result)
        lines.append("  ".join("T" if v else "F" for v in values) + "  |  " + ("T" if result else "F"))
    kind = "tautology (always true)" if all(results) else "contradiction (never true)" if not any(results) else "contingent"
    return ("\n".join(lines), kind)

def disc_inclusion(a, b, c, ab, ac, bc, abc):
    return a + b + c - ab - ac - bc + abc

def disc_graph(vertices, edges):
    vertices, edges = whole(vertices), whole(edges)
    return (2 * edges, 2 * edges / vertices, vertices * (vertices - 1) // 2, 2 - vertices + edges)

#prime test that is exact for every number this calculator can hold
def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, r = n - 1, 0
    while d % 2 == 0:
        d, r = d // 2, r + 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for step in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True

#break a number into its prime factors, handed back as {prime: how many times}
def factorize(n):
    factors, p = {}, 2
    while p * p <= n:
        while n % p == 0:
            factors[p] = factors.get(p, 0) + 1
            n //= p
        p += 1 if p == 2 else 2
        #once what is left is prime there is nothing more to find
        if p * p <= n and p > 1000 and is_prime(n):
            break
    if n > 1:
        factors[n] = factors.get(n, 0) + 1
    return factors

def euler_phi(n):
    result = n
    for p in factorize(n):
        result = result // p * (p - 1)
    return result

def nt_prime(n):
    n = whole(n)
    after = n + 1
    while not is_prime(after):
        after += 1
    before = n - 1
    while before > 1 and not is_prime(before):
        before -= 1
    return ("prime" if is_prime(n) else "not prime", before if before > 1 else "none", after)

def nt_factor(n):
    n = whole(n)
    if n < 2:
        raise ValueError("needs a whole number above 1")
    return " · ".join(f"{p}^{k}" if k > 1 else str(p) for p, k in sorted(factorize(n).items()))

def nt_divisors(n):
    n = whole(n)
    found = sorted({d for i in range(1, math.isqrt(n) + 1) if n % i == 0 for d in (i, n // i)})
    shown = ", ".join(str(d) for d in found) if len(found) <= 48 else "too many to list"
    return (len(found), sum(found), euler_phi(n), shown)

#chinese remainder theorem, also works when the moduli share factors (if a solution exists)
def nt_crt(remainders, moduli):
    x, m = 0, 1
    for r, n in zip(remainders, moduli):
        r, n = whole(r), whole(n)
        g, p, q = extended_gcd(m, n)
        if (r - x) % g:
            return ("no solution", "")
        x += m * ((r - x) // g * p % (n // g))
        m = m * n // g
        x %= m
    return (x, m)

def nt_congruence(a, b, n):
    a, b, n = whole(a), whole(b), whole(n)
    g = math.gcd(a, n)
    if b % g:
        return ("no solution", 0)
    first = (b // g) * mod_inverse(a // g, n // g) % (n // g)
    return (", ".join(str(first + i * (n // g)) for i in range(g)), g)

def mult_order(a, n):
    if math.gcd(a, n) != 1:
        raise ValueError("a and n must share no factors")
    value, order = a % n, 1
    while value != 1:
        value, order = value * a % n, order + 1
    return order

def nt_order(a, n):
    a, n = whole(a), whole(n)
    order = mult_order(a, n)
    return (order, euler_phi(n), "yes" if order == euler_phi(n) else "no")

def nt_primitive_root(n):
    n = whole(n)
    target = euler_phi(n)
    for a in range(1, n):
        if math.gcd(a, n) == 1 and mult_order(a, n) == target:
            return a
    return "none, the units mod n are not cyclic"

def nt_residues(a, p):
    a, p = whole(a), whole(p)
    symbol = pow(a, (p - 1) // 2, p)
    squares = sorted({i * i % p for i in range(1, p)})
    return (-1 if symbol == p - 1 else symbol, ", ".join(str(q) for q in squares) if p <= 200 else "too many to list")

def nt_diophantine(a, b, c):
    a, b, c = whole(a), whole(b), whole(c)
    g, x, y = extended_gcd(a, b)
    if c % g:
        return ("no whole number solutions", "")
    x, y = x * c // g, y * c // g
    return (f"x = {x},  y = {y}", f"x = {x} + {b // g}·t,  y = {y} - {a // g}·t")

def nt_count_primes(n):
    n = whole(n)
    if n > 5000000:
        raise ValueError("too large")
    sieve = bytearray([1]) * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, math.isqrt(n) + 1):
        if sieve[i]:
            sieve[i * i::i] = bytearray(len(sieve[i * i::i]))
    primes = [i for i in range(n + 1) if sieve[i]]
    return (len(primes), primes[-1] if primes else "none", n / math.log(n))

###ABSTRACT ALGEBRA###
def aa_units(n):
    n = whole(n)
    units = [a for a in range(1, n) if math.gcd(a, n) == 1]
    cyclic = any(mult_order(a, n) == len(units) for a in units)
    return (len(units), ", ".join(str(a) for a in units) if len(units) <= 60 else "too many to list", "yes" if cyclic else "no")

def aa_cyclic(n, k):
    n, k = whole(n), whole(k)
    order = n // math.gcd(n, k)
    made = sorted({k * i % n for i in range(order)})
    return (order, ", ".join(str(a) for a in made) if order <= 60 else "too many to list", euler_phi(n))

def aa_subgroups(n):
    n = whole(n)
    sizes = [d for d in range(1, n + 1) if n % d == 0]
    return (len(sizes), "\n".join(f"<{(n // d) % n}> has order {d}" for d in sizes))

#break a permutation typed as where 1, 2, 3 ... go into its cycles
def cycles_of(perm):
    perm = [whole(p) for p in perm]
    if sorted(perm) != list(range(1, len(perm) + 1)):
        raise ValueError("needs each of 1 to n once")
    seen, cycles = set(), []
    for start in range(1, len(perm) + 1):
        if start in seen:
            continue
        cycle, spot = [], start
        while spot not in seen:
            seen.add(spot)
            cycle.append(spot)
            spot = perm[spot - 1]
        if len(cycle) > 1:
            cycles.append(cycle)
    return perm, cycles

def show_cycles(cycles):
    return "".join("(" + " ".join(str(a) for a in cycle) + ")" for cycle in cycles) or "identity"

def aa_permutation(perm):
    perm, cycles = cycles_of(perm)
    swaps = sum(len(cycle) - 1 for cycle in cycles)
    return (show_cycles(cycles), math.lcm(*[len(c) for c in cycles]) if cycles else 1, "even" if swaps % 2 == 0 else "odd")

def aa_compose(first, second):
    first, _ = cycles_of(first)
    second, _ = cycles_of(second)
    #do the second one first, the way function composition is read
    result = [first[second[i] - 1] for i in range(len(first))]
    return (", ".join(str(a) for a in result), show_cycles(cycles_of(result)[1]))

###NUMERICAL ANALYSIS###
def num_bisection(f, a, b, tolerance):
    if f(a) * f(b) > 0:
        raise ValueError("f(a) and f(b) need opposite signs")
    steps = 0
    while (b - a) / 2 > tolerance and steps < 200:
        middle = (a + b) / 2
        if f(a) * f(middle) <= 0:
            b = middle
        else:
            a = middle
        steps += 1
    return ((a + b) / 2, steps, f((a + b) / 2))

def num_newton(f, x):
    for step in range(1, 101):
        new_x = x - f(x) / calc_derivative(f, x)
        if abs(new_x - x) < 1e-12:
            return (new_x, step)
        x = new_x
    raise ValueError("did not settle on a root")

def num_secant(f, x0, x1):
    for step in range(1, 101):
        x2 = x1 - f(x1) * (x1 - x0) / (f(x1) - f(x0))
        if abs(x2 - x1) < 1e-12:
            return (x2, step)
        x0, x1 = x1, x2
    raise ValueError("did not settle on a root")

def num_fixed_point(g, x):
    for step in range(1, 501):
        new_x = g(x)
        if abs(new_x - x) < 1e-12:
            return (new_x, step)
        x = new_x
    raise ValueError("did not settle, try another g(x) or starting value")

def num_error(true, approx):
    return (abs(true - approx), abs(true - approx) / abs(true), abs(true - approx) / abs(true) * 100)

def num_differences(f, a, h):
    return ((f(a + h) - f(a)) / h, (f(a) - f(a - h)) / h, (f(a + h) - f(a - h)) / (2 * h))

def num_lagrange(xs, ys, x):
    total = 0.0
    for i, (xi, yi) in enumerate(zip(xs, ys)):
        term = yi
        for j, xj in enumerate(xs):
            if j != i:
                term *= (x - xj) / (xi - xj)
        total += term
    return total

#newton's divided differences, the coefficients of the interpolating polynomial
def num_divided(xs, ys):
    table = list(ys)
    coefficients = [table[0]]
    for level in range(1, len(xs)):
        table = [(table[i + 1] - table[i]) / (xs[i + level] - xs[i]) for i in range(len(table) - 1)]
        coefficients.append(table[0])
    return show_list(coefficients)

#solve a small system of equations with gaussian elimination, used by the fitting formulas
def solve_linear(a, b):
    size = len(a)
    work = [list(row) + [b[i]] for i, row in enumerate(a)]
    for col in range(size):
        pivot = max(range(col, size), key=lambda r: abs(work[r][col]))
        if abs(work[pivot][col]) < 1e-14:
            raise ValueError("no unique solution")
        work[col], work[pivot] = work[pivot], work[col]
        for r in range(size):
            if r != col:
                factor = work[r][col] / work[col][col]
                work[r] = [value - factor * top for value, top in zip(work[r], work[col])]
    return [work[i][size] / work[i][i] for i in range(size)]

#least squares polynomial through the points, coefficients from the constant term up
def num_polyfit(xs, ys, degree):
    degree = whole(degree)
    a = [[math.fsum(x ** (i + j) for x in xs) for j in range(degree + 1)] for i in range(degree + 1)]
    b = [math.fsum(y * x ** i for x, y in zip(xs, ys)) for i in range(degree + 1)]
    coefficients = solve_linear(a, b)
    mean = statistics.fmean(ys)
    left_over = math.fsum((y - sum(c * x ** i for i, c in enumerate(coefficients))) ** 2 for x, y in zip(xs, ys))
    spread = math.fsum((y - mean) ** 2 for y in ys)
    terms = " + ".join(f"{show_number(c, 6)}" + ("" if i == 0 else "·x" if i == 1 else f"·x^{i}") for i, c in enumerate(coefficients))
    return (terms.replace("+ -", "- "), 1 - left_over / spread if spread else 1.0)

#jacobi and gauss seidel, two ways of creeping up on the solution of A·x = b
def num_iterate(a, b, rounds):
    size = a.rows
    grid = [[fnum(a[r, c]) for c in range(size)] for r in range(size)]
    right = [fnum(value) for value in as_column(b)]
    jacobi, seidel = [0.0] * size, [0.0] * size
    for step in range(whole(rounds)):
        jacobi = [(right[i] - sum(grid[i][j] * jacobi[j] for j in range(size) if j != i)) / grid[i][i] for i in range(size)]
        for i in range(size):
            seidel[i] = (right[i] - sum(grid[i][j] * seidel[j] for j in range(size) if j != i)) / grid[i][i]
    return (show_vector(jacobi), show_vector(seidel))

###COMPLEX VARIABLES###
def cx_forms(z):
    return (show_complex(z), abs(z), from_radians(cmath.phase(z)), show_complex(z.conjugate()))

def cx_arithmetic(z, w):
    return (show_complex(z + w), show_complex(z - w), show_complex(z * w), show_complex(z / w))

def cx_power(z, n):
    return show_complex(z ** n)

def cx_roots(z, n):
    n = whole(n)
    size, angle = abs(z) ** (1 / n), cmath.phase(z)
    return "\n".join(show_complex(cmath.rect(size, (angle + 2 * math.pi * k) / n)) for k in range(n))

def cx_functions(z):
    return (show_complex(cmath.exp(z)), show_complex(cmath.log(z)), show_complex(cmath.sqrt(z)),
            show_complex(cmath.sin(z)), show_complex(cmath.cos(z)))

def cx_quadratic(a, b, c):
    root = cmath.sqrt(b * b - 4 * a * c)
    return (show_complex((-b + root) / (2 * a)), show_complex((-b - root) / (2 * a)))

def cx_mobius(a, b, c, d, z):
    return show_complex((a * z + b) / (c * z + d))

def cx_cauchy_riemann(u, v):
    sp = need_sympy()
    x, y = sym("x"), sym("y")
    ux, uy, vx, vy = sp.diff(u, x), sp.diff(u, y), sp.diff(v, x), sp.diff(v, y)
    holds = sp.simplify(ux - vy) == 0 and sp.simplify(uy + vx) == 0
    return (sym_show(ux), sym_show(vy), sym_show(uy), sym_show(vx), "satisfied, f is analytic" if holds else "not satisfied")

def cx_harmonic(u):
    sp = need_sympy()
    x, y = sym("x"), sym("y")
    laplace = sp.simplify(sp.diff(u, x, 2) + sp.diff(u, y, 2))
    if laplace != 0:
        return (sym_show(laplace), "not harmonic", "")
    #build the partner v from the cauchy riemann equations
    partner = sp.integrate(sp.diff(u, x), y)
    partner += sp.integrate(sp.simplify(-sp.diff(u, y) - sp.diff(partner, x)), x)
    return ("0", "harmonic", sym_show(sp.simplify(partner)) + " + C")

def cx_residue(f, point):
    sp = need_sympy()
    return sym_and_decimal(sp.residue(f, sp.Symbol("z"), point))

def cx_series(f, point, terms):
    sp = need_sympy()
    return sym_show(sp.series(f, sp.Symbol("z"), point, whole(terms)).removeO())

###GRAPHS###
#every graph function gets a blank matplotlib figure followed by the same inputs its formula takes
numpy_module = None

#load numpy the first time a graph is drawn (it comes with matplotlib)
def need_numpy():
    global numpy_module
    if numpy_module is None:
        try:
            import numpy
        except ImportError:
            raise NeedsLibrary("Graphs need matplotlib.\nInstall it with: pip install matplotlib")
        numpy_module = numpy
    return numpy_module

CURVE_COLORS = ["#4FC3F7", "#2FA572", "#FFB74D", "#E57373", "#BA68C8", "#FFF176"]

#a dark set of axes that matches the rest of the app, kind can be "3d" or "polar"
def new_axes(fig, kind=None, title=""):
    fig.patch.set_facecolor("#242424")
    ax = fig.add_subplot(111, projection=kind)
    ax.set_facecolor("#1d1e1e")
    ax.tick_params(colors="#dce4ee")
    for spine in ax.spines.values():
        spine.set_color("#565b5e")
    if kind is None:
        ax.grid(True, color="#3a3f42", linewidth=0.6)
        ax.axhline(0, color="#8a8f93", linewidth=0.9)
        ax.axvline(0, color="#8a8f93", linewidth=0.9)
    if kind == "3d":
        for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
            axis.set_pane_color((0.11, 0.12, 0.12, 1.0))
            axis.label.set_color("#dce4ee")
    if title:
        ax.set_title(title, color="#dce4ee")
    return ax

def add_legend(ax):
    legend = ax.legend(facecolor="#2b2b2b", edgecolor="#565b5e")
    for text in legend.get_texts():
        text.set_color("#dce4ee")

#work a function out at many points, a point where it can't be worked out becomes a gap in the curve
def sample(f, a, b, count=600):
    np = need_numpy()
    xs = np.linspace(a, b, count)
    ys = np.empty(count)
    for i, x in enumerate(xs):
        try:
            ys[i] = f(float(x))
        except (ValueError, ZeroDivisionError, OverflowError, TypeError):
            ys[i] = np.nan
    return xs, ys

#keep one runaway spike (like tan near 90 degrees) from flattening the rest of the picture
def fit_height(ax, all_ys):
    np = need_numpy()
    values = np.concatenate([ys[np.isfinite(ys)] for ys in all_ys]) if all_ys else np.array([])
    if len(values) < 2:
        return
    low, high = np.percentile(values, [2, 98])
    room = (high - low) * 0.6 or 1.0
    ax.set_ylim(max(values.min(), low - room), min(values.max(), high + room))

#cut the line where the function jumps, so no vertical streak is drawn across the gap
def cut_jumps(ys):
    np = need_numpy()
    ys = ys.copy()
    steps = np.abs(np.diff(ys))
    finite = steps[np.isfinite(steps)]
    if len(finite):
        ys[1:][steps > 50 * (np.median(finite) + 1e-9) + 1e-6] = np.nan
    return ys

def graph_functions(fig, functions, a, b):
    ax = new_axes(fig)
    drawn = []
    for i, (text, f) in enumerate(functions):
        xs, ys = sample(f, a, b)
        drawn.append(ys)
        ax.plot(xs, cut_jumps(ys), color=CURVE_COLORS[i % len(CURVE_COLORS)], linewidth=2, label="y = " + text)
    fit_height(ax, drawn)
    ax.set_xlim(a, b)
    add_legend(ax)

def graph_parametric(fig, xt, yt, a, b):
    ax = new_axes(fig, title="parametric curve")
    ts, xs = sample(xt, a, b)
    ts, ys = sample(yt, a, b)
    ax.plot(xs, ys, color=CURVE_COLORS[0], linewidth=2)
    ax.set_aspect("equal", adjustable="datalim")

def graph_polar(fig, r, a, b):
    ax = new_axes(fig, "polar")
    ts, rs = sample(r, a, b)
    #the polar grid is always in radians, so turn degrees into radians when the switch is on DEG
    ax.plot([to_radians(t) for t in ts], rs, color=CURVE_COLORS[0], linewidth=2)
    ax.grid(True, color="#3a3f42")

#work a function of x and y out over a grid
def sample_grid(f, x1, x2, y1, y2, count):
    np = need_numpy()
    xs, ys = np.linspace(x1, x2, count), np.linspace(y1, y2, count)
    grid_x, grid_y = np.meshgrid(xs, ys)
    grid_z = np.empty_like(grid_x)
    for i in range(count):
        for j in range(count):
            try:
                grid_z[i, j] = f(float(grid_x[i, j]), float(grid_y[i, j]))
            except (ValueError, ZeroDivisionError, OverflowError, TypeError):
                grid_z[i, j] = np.nan
    return grid_x, grid_y, grid_z

def graph_implicit(fig, f, x1, x2, y1, y2):
    ax = new_axes(fig, title="curve where F(x, y) = 0")
    grid_x, grid_y, grid_z = sample_grid(f, x1, x2, y1, y2, 160)
    ax.contour(grid_x, grid_y, grid_z, levels=[0], colors=[CURVE_COLORS[0]], linewidths=2)
    ax.set_aspect("equal", adjustable="box")

def graph_surface(fig, f, x1, x2, y1, y2):
    ax = new_axes(fig, "3d")
    grid_x, grid_y, grid_z = sample_grid(f, x1, x2, y1, y2, 45)
    ax.plot_surface(grid_x, grid_y, grid_z, cmap="viridis", linewidth=0, antialiased=True)
    ax.set_xlabel("x"), ax.set_ylabel("y"), ax.set_zlabel("z")

def graph_contour(fig, f, x1, x2, y1, y2):
    ax = new_axes(fig, title="level curves")
    grid_x, grid_y, grid_z = sample_grid(f, x1, x2, y1, y2, 90)
    lines = ax.contour(grid_x, grid_y, grid_z, levels=14, cmap="viridis")
    ax.clabel(lines, inline=True, fontsize=8)

#short line segments showing the slope y' = f(x, y) everywhere, with one solution curve through the start point
def graph_slope_field(fig, f, x1, x2, y1, y2, x0, y0):
    np = need_numpy()
    ax = new_axes(fig, title="slope field and the solution through the start point")
    step_x, step_y = (x2 - x1) / 24, (y2 - y1) / 24
    for x in np.linspace(x1, x2, 25):
        for y in np.linspace(y1, y2, 25):
            try:
                slope = f(float(x), float(y))
            except (ValueError, ZeroDivisionError, OverflowError):
                continue
            #every segment is drawn the same length whatever its slope
            angle = math.atan2(slope * step_x / step_y, 1.0)
            dx, dy = 0.38 * step_x * math.cos(angle), 0.38 * step_y * math.sin(angle)
            ax.plot([x - dx, x + dx], [y - dy, y + dy], color="#6f777c", linewidth=1)
    #follow the solution left and right of the start point with runge kutta steps
    for direction in (1, -1):
        h = direction * (x2 - x1) / 400
        xs, ys, x, y = [x0], [y0], x0, y0
        try:
            while x1 <= x <= x2 and y1 - (y2 - y1) <= y <= y2 + (y2 - y1):
                k1 = f(x, y)
                k2 = f(x + h / 2, y + h / 2 * k1)
                k3 = f(x + h / 2, y + h / 2 * k2)
                k4 = f(x + h, y + h * k3)
                x, y = x + h, y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
                xs.append(x), ys.append(y)
        except (ValueError, ZeroDivisionError, OverflowError):
            pass
        ax.plot(xs, ys, color=CURVE_COLORS[2], linewidth=2.2)
    ax.plot([x0], [y0], "o", color=CURVE_COLORS[3])
    ax.set_xlim(x1, x2), ax.set_ylim(y1, y2)

def graph_vector_field(fig, p, q, x1, x2, y1, y2):
    np = need_numpy()
    ax = new_axes(fig, title="vector field")
    grid_x, grid_y, u = sample_grid(p, x1, x2, y1, y2, 18)
    grid_x, grid_y, v = sample_grid(q, x1, x2, y1, y2, 18)
    ax.quiver(grid_x, grid_y, u, v, np.hypot(u, v), cmap="viridis")

def graph_scatter(fig, xs, ys):
    ax = new_axes(fig, title="scatter plot with the least squares line")
    ax.scatter(xs, ys, color=CURVE_COLORS[0], zorder=3)
    slope, intercept = statistics.linear_regression(xs, ys)
    ends = [min(xs), max(xs)]
    ax.plot(ends, [intercept + slope * x for x in ends], color=CURVE_COLORS[2], linewidth=2,
            label=f"y = {show_number(intercept, 5)} + {show_number(slope, 5)}·x")
    add_legend(ax)

def graph_histogram(fig, data, bins):
    ax = new_axes(fig, title="histogram")
    ax.hist(data, bins=whole(bins), color=CURVE_COLORS[0], edgecolor="#1d1e1e")

def graph_box(fig, data):
    ax = new_axes(fig, title="box plot")
    #newer versions of matplotlib call a sideways box orientation, older ones call it vert
    try:
        parts = ax.boxplot(data, orientation="horizontal", patch_artist=True)
    except TypeError:
        parts = ax.boxplot(data, vert=False, patch_artist=True)
    for box in parts["boxes"]:
        box.set(facecolor=CURVE_COLORS[0], edgecolor="#dce4ee")
    for name in ("whiskers", "caps", "medians"):
        for line in parts[name]:
            line.set(color="#dce4ee")

def graph_normal(fig, a, b, mu, sigma):
    np = need_numpy()
    ax = new_axes(fig, title=f"area between a and b = {show_number(stat_normal(a, b, mu, sigma), 6)}")
    curve = statistics.NormalDist(mu, sigma)
    xs = np.linspace(mu - 4 * sigma, mu + 4 * sigma, 400)
    ax.plot(xs, [curve.pdf(x) for x in xs], color=CURVE_COLORS[0], linewidth=2)
    inside = np.linspace(max(a, mu - 4 * sigma), min(b, mu + 4 * sigma), 200)
    ax.fill_between(inside, [curve.pdf(x) for x in inside], color=CURVE_COLORS[1], alpha=0.6)

def graph_sequence(fig, term, start, end):
    ax = new_axes(fig, title="terms of the sequence")
    ns = list(range(whole(start), whole(end) + 1))
    ax.plot(ns, [term(n) for n in ns], "o", color=CURVE_COLORS[0])

#the picture versions of some calculus formulas
def graph_tangent(fig, f, a):
    ax = new_axes(fig, title="the function and its tangent line")
    slope, intercept = calc_tangent(f, a)
    width = max(2.0, abs(a))
    xs, ys = sample(f, a - width, a + width)
    ax.plot(xs, cut_jumps(ys), color=CURVE_COLORS[0], linewidth=2, label="f(x)")
    ax.plot(xs, slope * xs + intercept, color=CURVE_COLORS[2], linewidth=1.8, label="tangent")
    ax.plot([a], [f(a)], "o", color=CURVE_COLORS[3])
    fit_height(ax, [ys])
    add_legend(ax)

def graph_area(fig, f, a, b):
    ax = new_axes(fig, title=f"shaded area = {show_number(calc_integral(f, a, b), 8)}")
    margin = (b - a) * 0.25
    xs, ys = sample(f, a - margin, b + margin)
    ax.plot(xs, cut_jumps(ys), color=CURVE_COLORS[0], linewidth=2)
    inside_x, inside_y = sample(f, a, b, 300)
    ax.fill_between(inside_x, inside_y, color=CURVE_COLORS[1], alpha=0.55)
    fit_height(ax, [ys])

def graph_riemann(fig, f, a, b, n):
    ax = new_axes(fig, title="midpoint rectangles")
    n = whole(n)
    dx = (b - a) / n
    middles = [a + (i + 0.5) * dx for i in range(n)]
    ax.bar(middles, [f(m) for m in middles], width=dx, color=CURVE_COLORS[1], alpha=0.55, edgecolor="#dce4ee")
    xs, ys = sample(f, a, b)
    ax.plot(xs, ys, color=CURVE_COLORS[0], linewidth=2)

def graph_taylor(fig, f, a, degree):
    sp = need_sympy()
    x = sym("x")
    ax = new_axes(fig, title=f"f(x) and its Taylor polynomial of degree {whole(degree)}")
    center = float(a)
    exact, poly = sp.lambdify(x, f, "math"), sp.lambdify(x, c2_taylor(f, a, degree), "math")
    xs, ys = sample(exact, center - 4, center + 4)
    xs, ps = sample(poly, center - 4, center + 4)
    ax.plot(xs, cut_jumps(ys), color=CURVE_COLORS[0], linewidth=2, label="f(x)")
    ax.plot(xs, ps, color=CURVE_COLORS[2], linewidth=1.8, linestyle="--", label="Taylor polynomial")
    fit_height(ax, [ys])
    add_legend(ax)

#######END OF FORMULA FUNCTIONS#######

#######CLASS TABLES GO HERE SO EASY TO FIND AND CHANGE#######
#each class has three rows of its own keys, the angle mode it starts in, and its formulas
#a key is (label on the key, what it types)
#a formula has a name, the formula as text, its input boxes, its outputs, the function that solves it and an example for each box
#a formula with a "graph" entry also gets a Graph button, a formula with no inputs is just a reference card
#an input is normally one number. these kinds of input are different:
#   "f(x)"                  a function of x that is worked out as numbers
#   "data ..."              a list of numbers like 2, 4, 9
#   ("f(x)", "sym")         an expression kept exact, for formulas that hand back a formula
#   ("F", "syms")           several exact expressions with ; between them
#   ("A", "matrix")         a matrix, rows split by ; and entries by commas
#   ("f(x,y)", "fn:x,y")    a function of the letters after the colon, worked out as numbers
#   ("functions", "fns:x")  several of those with ; between them
#   ("z", "complex")        a complex number like 3 + 4i
#   ("groups", "groups")    several lists of numbers with ; between them
#   ("statement", "text")   plain text that the formula reads itself

#short helpers so the exact formulas below fit on one line
def exact(action):
    return lambda expr: sym_show(getattr(need_sympy(), action)(expr))

#formulas that show up in more than one class are written once here
F_ANTIDERIVATIVE = {"name": "Antiderivative (exact)", "formula": "∫ f(x) dx = F(x) + C",
                    "inputs": [("f(x)", "sym")], "outputs": ["F(x)"], "solve": calc_antiderivative, "ex": ["x*cos(x)"]}
F_RULES = {"name": "Trapezoid, Midpoint and Simpson", "formula": "n slices from a to b,  h = (b − a) / n\ntrapezoid: h·(½f₀ + f₁ + … + ½fₙ)\nSimpson: h/3·(f₀ + 4f₁ + 2f₂ + … + fₙ)   n even",
           "inputs": ["f(x)", "a", "b", "n"], "outputs": ["trapezoid", "midpoint", "Simpson"], "solve": c2_rules,
           "ex": ["sin(x)", "0", "π", "6"], "graph": graph_riemann}
F_DOT = {"name": "Dot Product and Angle", "formula": "u·v = Σ uᵢ·vᵢ\ncos θ = u·v / (|u|·|v|)\nθ follows the DEG / RAD switch",
         "inputs": ["data u", "data v"], "outputs": ["u·v", "|u|", "|v|", "θ"], "solve": c3_dot, "ex": ["1, 2, 3", "4, -5, 6"]}
F_CROSS = {"name": "Cross Product", "formula": "u × v is perpendicular to both\n|u × v| = area of their parallelogram",
           "inputs": ["data u", "data v"], "outputs": ["u × v", "|u × v|"], "solve": c3_cross, "ex": ["1, 2, 3", "4, -5, 6"]}
F_UNIT = {"name": "Magnitude and Unit Vector", "formula": "|u| = √(Σ uᵢ²)     û = u / |u|",
          "inputs": ["data u"], "outputs": ["|u|", "û"], "solve": c3_unit, "ex": ["3, 4, 12"]}
F_PROJECTION = {"name": "Projection", "formula": "comp = u·v / |v|\nproj of u onto v = (u·v / v·v)·v",
                "inputs": ["data u", "data v"], "outputs": ["scalar", "vector"], "solve": c3_projection, "ex": ["1, 2, 3", "1, 0, 1"]}
F_NUMERIC_ODE = {"name": "Euler, Heun and Runge-Kutta", "formula": "y′ = f(x, y),  y(x₀) = y₀,  step h\nEuler:  yₙ₊₁ = yₙ + h·f(xₙ, yₙ)\nRK4 uses four slopes per step",
                 "inputs": [("f(x,y)", "fn:x,y"), "x₀", "y₀", "h", "steps"], "outputs": ["x at the end", "Euler", "Heun", "RK4"],
                 "solve": de_numeric, "ex": ["x + y", "0", "1", "0.1", "10"]}
F_NEWTON = {"name": "Newton's Method", "formula": "xₙ₊₁ = xₙ − f(xₙ) / f′(xₙ)\nfinds where f(x) = 0 starting from a guess",
            "inputs": ["f(x)", "guess"], "outputs": ["root", "steps"], "solve": num_newton, "ex": ["x^3 - 2*x - 5", "2"]}
F_BINOMIAL = {"name": "Binomial Probability", "formula": "P(X = k) = nCk · pᵏ · (1 − p)ⁿ⁻ᵏ",
              "inputs": ["n", "k", "p"], "outputs": ["P(X = k)", "P(X ≤ k)", "P(X ≥ k)"], "solve": stat_binomial, "ex": ["10", "3", "0.5"]}
F_POISSON = {"name": "Poisson Probability", "formula": "P(X = k) = λᵏ · e^(−λ) / k!",
             "inputs": ["λ", "k"], "outputs": ["P(X = k)", "P(X ≤ k)"], "solve": stat_poisson, "ex": ["4", "2"]}
F_NORMAL = {"name": "Normal Probability", "formula": "P(a < X < b) for a normal curve with mean μ and std dev σ",
            "inputs": ["a", "b", "μ", "σ"], "outputs": ["P"], "solve": stat_normal, "ex": ["-1", "1", "0", "1"], "graph": graph_normal}
F_EXPECTED = {"name": "Expected Value", "formula": "E(X) = Σ x·P(x)\nVar(X) = Σ (x − μ)²·P(x)",
              "inputs": ["data x", "data P(x)"], "outputs": ["E(X)", "Var(X)", "σ"], "solve": stat_expected, "ex": ["0, 1, 2", "0.25, 0.5, 0.25"]}
F_SOLVE_SYSTEM = {"name": "Solve A·x = b", "formula": "any number of equations and unknowns\nA holds the coefficients, b the right sides",
                  "inputs": [("A", "matrix"), ("b", "matrix")], "outputs": ["solution"], "solve": la_solve,
                  "ex": ["1,1,1; 0,2,5; 2,5,-1", "6; -4; 27"]}
F_NORMS = {"name": "Norms and Condition Number", "formula": "Frobenius = √(Σ aᵢⱼ²)\n‖A‖∞ = largest row sum\ncond = ‖A‖∞ · ‖A⁻¹‖∞",
           "inputs": [("A", "matrix")], "outputs": ["Frobenius", "‖A‖∞", "condition"], "solve": la_norms, "ex": ["4,1; 2,3"]}

#keys shared by the classes that work on functions of x
KEYS_CALCULUS = [
    [("sin", "sin("), ("cos", "cos("), ("tan", "tan("), ("ln", "ln("), ("log", "log(")],
    [("x", "x"), ("x²", "^2"), ("xⁿ", "^"), ("√", "√("), ("eˣ", "e^(")],
    [("π", "π"), ("e", "e"), ("|x|", "abs("), ("∞", "inf"), (",", ",")],
]
#keys for the counting and whole number classes
KEYS_COUNTING = [
    [("n!", "fact("), ("nCr", "ncr("), ("nPr", "npr("), ("mod", "%"), (",", ",")],
    [("gcd", "gcd("), ("lcm", "lcm("), ("x²", "^2"), ("xⁿ", "^"), ("√", "√(")],
    [("⌊x⌋", "floor("), ("⌈x⌉", "ceil("), ("|x|", "abs("), ("ln", "ln("), ("log", "log(")],
]

CLASSES = {
    "Algebra": {
        "angle": "DEG",
        "keys": [
            [("x²", "^2"), ("xⁿ", "^"), ("√", "√("), ("³√", "cbrt("), ("|x|", "abs(")],
            [("ln", "ln("), ("log", "log("), ("eˣ", "e^("), ("10ˣ", "10^("), (",", ",")],
            [("x", "x"), ("1/x", "1/("), ("mod", "%"), ("π", "π"), ("e", "e")],
        ],
        "formulas": [
            {"name": "Quadratic Formula", "formula": "ax² + bx + c = 0\nx = (−b ± √(b² − 4ac)) / 2a",
             "inputs": ["a", "b", "c"], "outputs": ["x₁", "x₂"], "solve": alg_quadratic, "ex": ["1", "-5", "6"]},
            {"name": "Solve an Equation (exact)", "formula": "left side = right side, solved for x\ntype both sides with x in them",
             "inputs": [("left side", "sym"), ("right side", "sym")], "outputs": ["x", "as decimals"], "solve": alg_solve, "ex": ["x^3 - 4*x", "0"]},
            {"name": "Simplify", "formula": "rewrites an expression in its simplest form",
             "inputs": [("expression", "sym")], "outputs": ["simplified"], "solve": exact("simplify"), "ex": ["(x^2 - 1)/(x - 1)"]},
            {"name": "Expand", "formula": "multiplies everything out\n(a + b)² = a² + 2ab + b²",
             "inputs": [("expression", "sym")], "outputs": ["expanded"], "solve": exact("expand"), "ex": ["(x + 2)^3"]},
            {"name": "Factor", "formula": "writes a polynomial as a product\na² − b² = (a − b)(a + b)",
             "inputs": [("expression", "sym")], "outputs": ["factored"], "solve": exact("factor"), "ex": ["x^3 - 6*x^2 + 11*x - 6"]},
            {"name": "Polynomial Roots", "formula": "every root of a polynomial in x\nthe complex ones too",
             "inputs": [("polynomial", "sym")], "outputs": ["roots"], "solve": alg_roots, "ex": ["x^3 - 1"]},
            {"name": "Polynomial Division", "formula": "top = quotient · bottom + remainder",
             "inputs": [("top", "sym"), ("bottom", "sym")], "outputs": ["quotient", "remainder"], "solve": alg_divide, "ex": ["x^3 - 2*x + 1", "x - 2"]},
            {"name": "Discriminant", "formula": "D = b² − 4ac",
             "inputs": ["a", "b", "c"], "outputs": ["D"], "solve": lambda a, b, c: b * b - 4 * a * c, "ex": ["1", "-5", "6"]},
            {"name": "Vertex of a Parabola", "formula": "y = ax² + bx + c\nh = −b / 2a     k = c − b² / 4a",
             "inputs": ["a", "b", "c"], "outputs": ["h", "k"], "solve": lambda a, b, c: (-b / (2 * a), c - b * b / (4 * a)), "ex": ["1", "-4", "7"]},
            {"name": "Complete the Square", "formula": "ax² + bx + c = a·(x − h)² + k",
             "inputs": ["a", "b", "c"], "outputs": ["form", "h", "k"], "solve": alg_square, "ex": ["2", "-8", "3"]},
            {"name": "Slope", "formula": "m = (y₂ − y₁) / (x₂ − x₁)",
             "inputs": ["x₁", "y₁", "x₂", "y₂"], "outputs": ["m"], "solve": lambda x1, y1, x2, y2: (y2 - y1) / (x2 - x1), "ex": ["1", "2", "4", "8"]},
            {"name": "Line Through Two Points", "formula": "y = m·x + b",
             "inputs": ["x₁", "y₁", "x₂", "y₂"], "outputs": ["m", "b"], "solve": alg_line, "ex": ["1", "2", "4", "8"]},
            {"name": "Distance", "formula": "d = √( (x₂ − x₁)² + (y₂ − y₁)² )",
             "inputs": ["x₁", "y₁", "x₂", "y₂"], "outputs": ["d"], "solve": lambda x1, y1, x2, y2: math.hypot(x2 - x1, y2 - y1), "ex": ["0", "0", "3", "4"]},
            {"name": "Midpoint", "formula": "M = ( (x₁ + x₂) / 2 , (y₁ + y₂) / 2 )",
             "inputs": ["x₁", "y₁", "x₂", "y₂"], "outputs": ["x", "y"], "solve": lambda x1, y1, x2, y2: ((x1 + x2) / 2, (y1 + y2) / 2), "ex": ["0", "0", "3", "4"]},
            {"name": "System of 2 Equations", "formula": "a₁x + b₁y = c₁\na₂x + b₂y = c₂",
             "inputs": ["a₁", "b₁", "c₁", "a₂", "b₂", "c₂"], "outputs": ["x", "y"], "solve": alg_system, "ex": ["2", "1", "5", "1", "-1", "1"]},
            dict(F_SOLVE_SYSTEM, name="System of Equations (any size)"),
            {"name": "Arithmetic Sequence", "formula": "aₙ = a₁ + (n − 1)·d\nSₙ = n/2 · (2a₁ + (n − 1)·d)",
             "inputs": ["a₁", "d", "n"], "outputs": ["aₙ", "Sₙ"], "solve": alg_arithmetic, "ex": ["3", "4", "10"]},
            {"name": "Geometric Sequence", "formula": "aₙ = a₁ · rⁿ⁻¹\nSₙ = a₁ · (1 − rⁿ) / (1 − r)",
             "inputs": ["a₁", "r", "n"], "outputs": ["aₙ", "Sₙ"], "solve": alg_geometric, "ex": ["2", "3", "5"]},
            {"name": "Change of Base", "formula": "log_b(x) = ln(x) / ln(b)",
             "inputs": ["x", "b"], "outputs": ["log"], "solve": lambda x, b: math.log(x) / math.log(b), "ex": ["8", "2"]},
            {"name": "Simple Interest", "formula": "I = P·r·t     r as a decimal",
             "inputs": ["P", "r", "t"], "outputs": ["I", "total"], "solve": lambda p, r, t: (p * r * t, p + p * r * t), "ex": ["1000", "0.05", "3"]},
            {"name": "Compound Interest", "formula": "A = P · (1 + r/n)^(n·t)     r as a decimal",
             "inputs": ["P", "r", "n", "t"], "outputs": ["A"], "solve": lambda p, r, n, t: p * (1 + r / n) ** (n * t), "ex": ["1000", "0.05", "12", "3"]},
            {"name": "Continuous Growth", "formula": "A = P · e^(r·t)     r as a decimal",
             "inputs": ["P", "r", "t"], "outputs": ["A"], "solve": lambda p, r, t: p * math.exp(r * t), "ex": ["1000", "0.05", "3"]},
            {"name": "Percent Change", "formula": "% change = (new − old) / old · 100",
             "inputs": ["old", "new"], "outputs": ["%"], "solve": lambda old, new: (new - old) / old * 100, "ex": ["80", "100"]},
            {"name": "Exponent and Log Rules", "formula": "aᵐ · aⁿ = aᵐ⁺ⁿ\naᵐ / aⁿ = aᵐ⁻ⁿ\n(aᵐ)ⁿ = aᵐⁿ\na⁻ⁿ = 1 / aⁿ\n\nlog(xy) = log x + log y\nlog(x/y) = log x − log y\nlog(xⁿ) = n · log x",
             "inputs": []},
            {"name": "Factoring Patterns", "formula": "a² − b² = (a − b)(a + b)\na² ± 2ab + b² = (a ± b)²\na³ + b³ = (a + b)(a² − ab + b²)\na³ − b³ = (a − b)(a² + ab + b²)\n\nbinomial theorem:\n(a + b)ⁿ = Σ nCk · aⁿ⁻ᵏ · bᵏ",
             "inputs": []},
        ],
    },
    "Geometry": {
        "angle": "DEG",
        "keys": [
            [("π", "π"), ("√", "√("), ("x²", "^2"), ("x³", "^3"), (",", ",")],
            [("sin", "sin("), ("cos", "cos("), ("tan", "tan("), ("hyp", "hyp("), ("|x|", "abs(")],
            [("sin⁻¹", "asin("), ("cos⁻¹", "acos("), ("tan⁻¹", "atan("), ("→rad", "rad("), ("→deg", "deg(")],
        ],
        "formulas": [
            {"name": "Pythagorean Theorem", "formula": "c = √(a² + b²)",
             "inputs": ["a", "b"], "outputs": ["c"], "solve": lambda a, b: math.hypot(a, b), "ex": ["3", "4"]},
            {"name": "Circle", "formula": "A = π·r²     C = 2·π·r",
             "inputs": ["r"], "outputs": ["A", "C"], "solve": lambda r: (math.pi * r * r, 2 * math.pi * r), "ex": ["5"]},
            {"name": "Sector and Arc", "formula": "arc = r·θ     area = ½·r²·θ\nθ follows the DEG / RAD switch",
             "inputs": ["r", "θ"], "outputs": ["arc", "area"], "solve": geo_sector, "ex": ["5", "60"]},
            {"name": "Ellipse", "formula": "A = π·a·b\ne = √(a² − b²) / a\nperimeter by Ramanujan's approximation",
             "inputs": ["a", "b"], "outputs": ["A", "perimeter ≈", "eccentricity"], "solve": geo_ellipse, "ex": ["5", "3"]},
            {"name": "Rectangle", "formula": "A = l·w     P = 2·(l + w)",
             "inputs": ["l", "w"], "outputs": ["A", "P"], "solve": lambda l, w: (l * w, 2 * (l + w)), "ex": ["4", "7"]},
            {"name": "Triangle Area", "formula": "A = ½·b·h",
             "inputs": ["b", "h"], "outputs": ["A"], "solve": lambda b, h: b * h / 2, "ex": ["6", "4"]},
            {"name": "Heron's Formula", "formula": "s = (a + b + c) / 2\nA = √( s(s − a)(s − b)(s − c) )",
             "inputs": ["a", "b", "c"], "outputs": ["A"], "solve": geo_heron, "ex": ["3", "4", "5"]},
            {"name": "Trapezoid", "formula": "A = ½·(a + b)·h",
             "inputs": ["a", "b", "h"], "outputs": ["A"], "solve": lambda a, b, h: (a + b) * h / 2, "ex": ["3", "5", "4"]},
            {"name": "Regular Polygon", "formula": "A = n·s² / (4·tan(180° / n))\ninterior angle = (n − 2)·180° / n",
             "inputs": ["n", "s"], "outputs": ["A", "P", "interior °"], "solve": geo_polygon, "ex": ["6", "2"]},
            {"name": "Rectangular Prism", "formula": "V = l·w·h     SA = 2·(lw + lh + wh)",
             "inputs": ["l", "w", "h"], "outputs": ["V", "SA"], "solve": lambda l, w, h: (l * w * h, 2 * (l * w + l * h + w * h)), "ex": ["2", "3", "4"]},
            {"name": "Cylinder", "formula": "V = π·r²·h     SA = 2·π·r·(r + h)",
             "inputs": ["r", "h"], "outputs": ["V", "SA"], "solve": lambda r, h: (math.pi * r * r * h, 2 * math.pi * r * (r + h)), "ex": ["2", "5"]},
            {"name": "Cone", "formula": "V = ⅓·π·r²·h     SA = π·r·(r + l)\nslant l = √(r² + h²)",
             "inputs": ["r", "h"], "outputs": ["V", "SA", "slant l"], "solve": geo_cone, "ex": ["3", "4"]},
            {"name": "Sphere", "formula": "V = 4/3·π·r³     SA = 4·π·r²",
             "inputs": ["r"], "outputs": ["V", "SA"], "solve": lambda r: (4 / 3 * math.pi * r ** 3, 4 * math.pi * r * r), "ex": ["3"]},
            {"name": "Pyramid", "formula": "V = ⅓·B·h     B is the area of the base",
             "inputs": ["B", "h"], "outputs": ["V"], "solve": lambda base, h: base * h / 3, "ex": ["9", "4"]},
        ],
    },
    "Trigonometry": {
        "angle": "DEG",
        "keys": [
            [("sin", "sin("), ("cos", "cos("), ("tan", "tan("), ("π", "π"), (",", ",")],
            [("sin⁻¹", "asin("), ("cos⁻¹", "acos("), ("tan⁻¹", "atan("), ("√", "√("), ("x²", "^2")],
            [("csc", "csc("), ("sec", "sec("), ("cot", "cot("), ("→rad", "rad("), ("→deg", "deg(")],
        ],
        "formulas": [
            {"name": "All Six Trig Functions", "formula": "sin, cos, tan and their reciprocals\nθ follows the DEG / RAD switch",
             "inputs": ["θ"], "outputs": ["sin", "cos", "tan", "csc", "sec", "cot"], "solve": trig_all, "ex": ["30"]},
            {"name": "Right Triangle", "formula": "legs a and b, angle A is across from a\nc = √(a² + b²)     tan A = a / b",
             "inputs": ["a", "b"], "outputs": ["c", "A", "B"], "solve": trig_right, "ex": ["3", "4"]},
            {"name": "Law of Sines (find side)", "formula": "a / sin A = b / sin B",
             "inputs": ["a", "A", "B"], "outputs": ["b"], "solve": lambda a, angle_a, angle_b: a * calc_sin(angle_b) / calc_sin(angle_a), "ex": ["10", "30", "45"]},
            {"name": "Law of Sines (find angle)", "formula": "sin B = b · sin A / a\ngives the acute answer, the other one is 180° − B",
             "inputs": ["a", "A", "b"], "outputs": ["B"], "solve": lambda a, angle_a, b: calc_asin(b * calc_sin(angle_a) / a), "ex": ["10", "30", "14"]},
            {"name": "Law of Cosines (find side)", "formula": "c² = a² + b² − 2ab·cos C",
             "inputs": ["a", "b", "C"], "outputs": ["c"], "solve": lambda a, b, angle_c: math.sqrt(a * a + b * b - 2 * a * b * calc_cos(angle_c)), "ex": ["5", "7", "60"]},
            {"name": "Law of Cosines (find angle)", "formula": "cos C = (a² + b² − c²) / 2ab",
             "inputs": ["a", "b", "c"], "outputs": ["C"], "solve": lambda a, b, c: calc_acos((a * a + b * b - c * c) / (2 * a * b)), "ex": ["5", "7", "8"]},
            {"name": "Triangle Area (SAS)", "formula": "A = ½·a·b·sin C",
             "inputs": ["a", "b", "C"], "outputs": ["A"], "solve": lambda a, b, angle_c: a * b * calc_sin(angle_c) / 2, "ex": ["5", "7", "60"]},
            {"name": "Degrees to Radians", "formula": "rad = deg · π / 180",
             "inputs": ["deg"], "outputs": ["rad"], "solve": math.radians, "ex": ["180"]},
            {"name": "Radians to Degrees", "formula": "deg = rad · 180 / π",
             "inputs": ["rad"], "outputs": ["deg"], "solve": math.degrees, "ex": ["π/3"]},
            {"name": "Polar to Rectangular", "formula": "x = r·cos θ     y = r·sin θ",
             "inputs": ["r", "θ"], "outputs": ["x", "y"], "solve": lambda r, theta: (r * calc_cos(theta), r * calc_sin(theta)), "ex": ["2", "60"]},
            {"name": "Rectangular to Polar", "formula": "r = √(x² + y²)     θ = tan⁻¹(y / x)",
             "inputs": ["x", "y"], "outputs": ["r", "θ"], "solve": trig_to_polar, "ex": ["1", "1"]},
            {"name": "Amplitude and Period", "formula": "y = A·sin(B·x)\namplitude = |A|     period = 360° / |B|  or  2π / |B|",
             "inputs": ["A", "B"], "outputs": ["amplitude", "period"], "solve": trig_wave, "ex": ["3", "2"]},
            {"name": "Unit Circle", "formula": "angle    sin     cos     tan\n0°       0       1       0\n30°      1/2     √3/2    √3/3\n45°      √2/2    √2/2    1\n60°      √3/2    1/2     √3\n90°      1       0       undefined",
             "inputs": []},
            {"name": "Pythagorean Identities", "formula": "sin²θ + cos²θ = 1\n1 + tan²θ = sec²θ\n1 + cot²θ = csc²θ",
             "inputs": []},
            {"name": "Sum and Difference", "formula": "sin(A ± B) = sin A·cos B ± cos A·sin B\ncos(A ± B) = cos A·cos B ∓ sin A·sin B\ntan(A ± B) = (tan A ± tan B) / (1 ∓ tan A·tan B)",
             "inputs": []},
            {"name": "Double and Half Angle", "formula": "sin 2θ = 2·sin θ·cos θ\ncos 2θ = cos²θ − sin²θ\n           = 2cos²θ − 1\n           = 1 − 2sin²θ\ntan 2θ = 2·tan θ / (1 − tan²θ)\n\nsin²θ = (1 − cos 2θ) / 2\ncos²θ = (1 + cos 2θ) / 2",
             "inputs": []},
        ],
    },
    "Calculus I": {
        #calculus is done in radians
        "angle": "RAD",
        "keys": KEYS_CALCULUS,
        "formulas": [
            {"name": "Derivative (exact formula)", "formula": "f′(x) worked out as a formula",
             "inputs": [("f(x)", "sym")], "outputs": ["f′(x)"], "solve": calc_exact_derivative, "ex": ["x^2*sin(x)"]},
            {"name": "Derivative at a Point", "formula": "f′(a) = slope of f at x = a",
             "inputs": ["f(x)", "a"], "outputs": ["f′(a)"], "solve": calc_derivative, "ex": ["x^3", "2"], "graph": graph_tangent},
            {"name": "Higher Derivative (exact)", "formula": "the n-th derivative of f as a formula",
             "inputs": [("f(x)", "sym"), "n"], "outputs": ["f⁽ⁿ⁾(x)"], "solve": calc_exact_nth, "ex": ["x^5 + sin(x)", "3"]},
            {"name": "Second Derivative at a Point", "formula": "f″(a)   positive is concave up, negative is concave down",
             "inputs": ["f(x)", "a"], "outputs": ["f″(a)"], "solve": calc_second_derivative, "ex": ["x^3", "2"]},
            {"name": "Tangent Line", "formula": "y = m·x + b     touching f at x = a",
             "inputs": ["f(x)", "a"], "outputs": ["m", "b"], "solve": calc_tangent, "ex": ["x^2", "1"], "graph": graph_tangent},
            {"name": "Linear Approximation", "formula": "L(x) = f(a) + f′(a)·(x − a)",
             "inputs": [("f(x)", "sym"), ("a", "sym")], "outputs": ["L(x)"], "solve": calc_linear, "ex": ["√(x)", "4"]},
            {"name": "Limit (exact)", "formula": "lim f(x) as x → a\ntype inf for infinity",
             "inputs": [("f(x)", "sym"), ("a", "sym")], "outputs": ["limit", "from left", "from right"], "solve": calc_exact_limit, "ex": ["sin(x)/x", "0"]},
            {"name": "Limit (by numbers)", "formula": "lim f(x) as x → a\nif left and right match, that is the limit",
             "inputs": ["f(x)", "a"], "outputs": ["from left", "from right"], "solve": calc_limit, "ex": ["(x^2 - 1)/(x - 1)", "1"]},
            {"name": "Critical Points", "formula": "solve f′(x) = 0\nf″ > 0 is a local min, f″ < 0 a local max",
             "inputs": [("f(x)", "sym")], "outputs": ["points"], "solve": calc_critical, "ex": ["x^3 - 3*x"]},
            {"name": "Implicit Differentiation", "formula": "F(x, y) = 0\ndy/dx = −F_x / F_y",
             "inputs": [("F(x,y)", "sym")], "outputs": ["dy/dx"], "solve": calc_implicit, "ex": ["x^2 + y^2 - 25"]},
            F_ANTIDERIVATIVE,
            {"name": "Definite Integral", "formula": "∫ f(x) dx   from a to b",
             "inputs": ["f(x)", "a", "b"], "outputs": ["∫"], "solve": calc_integral, "ex": ["x^2", "0", "3"], "graph": graph_area},
            {"name": "Riemann Sum", "formula": "n rectangles from a to b\nΔx = (b − a) / n",
             "inputs": ["f(x)", "a", "b", "n"], "outputs": ["left", "right", "midpoint"], "solve": calc_riemann, "ex": ["x^2", "0", "3", "6"], "graph": graph_riemann},
            {"name": "Average Value", "formula": "f_avg = 1 / (b − a) · ∫ f(x) dx   from a to b",
             "inputs": ["f(x)", "a", "b"], "outputs": ["f_avg"], "solve": lambda f, a, b: calc_integral(f, a, b) / (b - a), "ex": ["x^2", "0", "3"]},
            {"name": "Arc Length", "formula": "L = ∫ √(1 + f′(x)²) dx   from a to b",
             "inputs": ["f(x)", "a", "b"], "outputs": ["L"],
             "solve": lambda f, a, b: calc_integral(lambda x: math.sqrt(1 + calc_derivative(f, x) ** 2), a, b), "ex": ["x^2", "0", "1"]},
            {"name": "Volume of Revolution", "formula": "disk method around the x axis\nV = π · ∫ f(x)² dx   from a to b",
             "inputs": ["f(x)", "a", "b"], "outputs": ["V"],
             "solve": lambda f, a, b: math.pi * calc_integral(lambda x: f(x) ** 2, a, b), "ex": ["√(x)", "0", "4"]},
            F_NEWTON,
            {"name": "Derivative Rules", "formula": "power:     d/dx xⁿ = n·xⁿ⁻¹\nproduct:   (f·g)′ = f′·g + f·g′\nquotient:  (f/g)′ = (f′·g − f·g′) / g²\nchain:     f(g(x))′ = f′(g(x))·g′(x)",
             "inputs": []},
            {"name": "Common Derivatives", "formula": "d/dx sin x = cos x\nd/dx cos x = −sin x\nd/dx tan x = sec²x\nd/dx eˣ = eˣ\nd/dx aˣ = aˣ·ln a\nd/dx ln x = 1 / x\nd/dx sin⁻¹x = 1 / √(1 − x²)\nd/dx tan⁻¹x = 1 / (1 + x²)",
             "inputs": []},
            {"name": "Common Integrals", "formula": "∫ xⁿ dx = xⁿ⁺¹ / (n + 1) + C\n∫ 1/x dx = ln|x| + C\n∫ eˣ dx = eˣ + C\n∫ sin x dx = −cos x + C\n∫ cos x dx = sin x + C\n∫ sec²x dx = tan x + C\n\nby parts:  ∫ u dv = u·v − ∫ v du",
             "inputs": []},
            {"name": "Big Theorems", "formula": "intermediate value: a continuous f on [a, b]\n  takes every value between f(a) and f(b)\nmean value: some c in (a, b) has\n  f′(c) = (f(b) − f(a)) / (b − a)\nfundamental theorem:\n  ∫ f(x) dx from a to b = F(b) − F(a)\n  d/dx ∫ f(t) dt from a to x = f(x)",
             "inputs": []},
        ],
    },
    "Calculus II": {
        "angle": "RAD",
        "keys": [
            [("x", "x"), ("n", "n"), ("t", "t"), ("∞", "inf"), (",", ",")],
            [("sin", "sin("), ("cos", "cos("), ("tan", "tan("), ("ln", "ln("), ("eˣ", "e^(")],
            [("x²", "^2"), ("xⁿ", "^"), ("√", "√("), ("π", "π"), ("n!", "fact(")],
        ],
        "formulas": [
            F_ANTIDERIVATIVE,
            {"name": "Definite Integral (exact)", "formula": "∫ f(x) dx from a to b, as an exact value\ntype inf for an improper integral",
             "inputs": [("f(x)", "sym"), ("a", "sym"), ("b", "sym")], "outputs": ["∫"], "solve": c2_definite, "ex": ["x*e^x", "0", "1"]},
            {"name": "Improper Integral", "formula": "∫ f(x) dx with a limit at infinity\ntype inf or -inf for the limit",
             "inputs": [("f(x)", "sym"), ("a", "sym"), ("b", "sym")], "outputs": ["∫"], "solve": c2_definite, "ex": ["1/x^2", "1", "inf"]},
            {"name": "Partial Fractions", "formula": "splits a fraction of polynomials into simple pieces\nP(x) / ((x − a)(x − b)) = A/(x − a) + B/(x − b)",
             "inputs": [("fraction", "sym")], "outputs": ["pieces"], "solve": c2_partial_fractions, "ex": ["(3*x + 5)/(x^2 + 3*x + 2)"]},
            F_RULES,
            {"name": "Arc Length (parametric)", "formula": "L = ∫ √( x′(t)² + y′(t)² ) dt   from a to b",
             "inputs": [("x(t)", "fn:t"), ("y(t)", "fn:t"), "a", "b"], "outputs": ["L"], "solve": c2_param_length, "ex": ["cos(t)", "sin(t)", "0", "π"]},
            {"name": "Polar Area and Arc Length", "formula": "A = ½ · ∫ r² dθ\nL = ∫ √( r² + r′² ) dθ\ntype θ as t",
             "inputs": [("r(t)", "fn:t"), "a", "b"], "outputs": ["area", "arc length"], "solve": c2_polar, "ex": ["1 + cos(t)", "0", "2*π"]},
            {"name": "Surface Area of Revolution", "formula": "around the x axis\nS = 2π · ∫ f(x)·√(1 + f′(x)²) dx",
             "inputs": ["f(x)", "a", "b"], "outputs": ["S"], "solve": c2_surface, "ex": ["x^3", "0", "1"]},
            {"name": "Sequence Limit", "formula": "lim a(n) as n → ∞",
             "inputs": [("a(n)", "sym")], "outputs": ["limit"], "solve": c2_sequence_limit, "ex": ["(2*n + 1)/(n + 3)"]},
            {"name": "Partial Sum", "formula": "Σ a(n)   for n from the first value to the last",
             "inputs": [("a(n)", "fn:n"), "from", "to"], "outputs": ["sum"], "solve": c2_partial_sum, "ex": ["1/n^2", "1", "100"]},
            {"name": "Infinite Series", "formula": "Σ a(n)   from the first n to ∞",
             "inputs": [("a(n)", "sym"), ("from n =", "sym")], "outputs": ["sum", "verdict"], "solve": c2_series_sum, "ex": ["1/n^2", "1"]},
            {"name": "Geometric Series", "formula": "a + a·r + a·r² + …  = a / (1 − r)   when |r| < 1",
             "inputs": ["a", "r"], "outputs": ["sum"], "solve": c2_geometric, "ex": ["3", "0.5"]},
            {"name": "Ratio Test", "formula": "L = lim | a(n+1) / a(n) |\nL < 1 converges, L > 1 diverges, L = 1 can't tell",
             "inputs": [("a(n)", "sym")], "outputs": ["L", "verdict"], "solve": c2_ratio, "ex": ["n/2^n"]},
            {"name": "Radius of Convergence", "formula": "power series Σ c(n)·(x − a)ⁿ\nR = lim | c(n) / c(n+1) |",
             "inputs": [("c(n)", "sym")], "outputs": ["R"], "solve": c2_radius, "ex": ["1/(n*3^n)"]},
            {"name": "Taylor Polynomial", "formula": "f(a) + f′(a)(x − a) + f″(a)/2!·(x − a)² + …",
             "inputs": [("f(x)", "sym"), ("a", "sym"), "degree"], "outputs": ["polynomial"],
             "solve": lambda f, a, degree: sym_show(c2_taylor(f, a, degree)), "ex": ["cos(x)", "0", "4"], "graph": graph_taylor},
            {"name": "Integration Techniques", "formula": "substitution:  ∫ f(g(x))·g′(x) dx = ∫ f(u) du\nby parts:      ∫ u dv = u·v − ∫ v du\n   pick u by LIATE: log, inverse trig,\n   algebraic, trig, exponential\npartial fractions for P(x) / Q(x)\ntrig powers: use sin² + cos² = 1 and\n   the half angle formulas",
             "inputs": []},
            {"name": "Trig Substitution", "formula": "√(a² − x²)   x = a·sin θ\n√(a² + x²)   x = a·tan θ\n√(x² − a²)   x = a·sec θ",
             "inputs": []},
            {"name": "Convergence Tests", "formula": "divergence: if a(n) does not → 0, diverges\np-series Σ 1/nᵖ: converges when p > 1\ngeometric Σ a·rⁿ: converges when |r| < 1\nintegral test: same as ∫ f(x) dx\ncomparison: smaller than a convergent one\nlimit comparison: lim a(n)/b(n) = c > 0\nalternating: terms shrink to 0\nratio and root: L < 1 converges",
             "inputs": []},
            {"name": "Common Maclaurin Series", "formula": "eˣ = Σ xⁿ / n!\nsin x = Σ (−1)ⁿ·x²ⁿ⁺¹ / (2n + 1)!\ncos x = Σ (−1)ⁿ·x²ⁿ / (2n)!\n1 / (1 − x) = Σ xⁿ          |x| < 1\nln(1 + x) = Σ (−1)ⁿ⁺¹·xⁿ / n   |x| < 1\ntan⁻¹x = Σ (−1)ⁿ·x²ⁿ⁺¹ / (2n + 1)",
             "inputs": []},
            {"name": "L'Hôpital's Rule", "formula": "for 0/0 or ∞/∞:\nlim f(x) / g(x) = lim f′(x) / g′(x)\n\nrewrite 0·∞, ∞ − ∞, 1^∞, 0⁰ and ∞⁰\ninto a fraction first",
             "inputs": []},
        ],
    },
    "Calculus III": {
        "angle": "RAD",
        "keys": [
            [("x", "x"), ("y", "y"), ("z", "z"), ("t", "t"), (",", ",")],
            [("sin", "sin("), ("cos", "cos("), ("tan", "tan("), ("√", "√("), ("x²", "^2")],
            [("xⁿ", "^"), ("π", "π"), ("e", "e"), ("ln", "ln("), (";", ";")],
        ],
        "formulas": [
            F_DOT, F_CROSS, F_UNIT, F_PROJECTION,
            {"name": "Triple Scalar Product", "formula": "u · (v × w)\nits size is the volume of the box they span",
             "inputs": ["data u", "data v", "data w"], "outputs": ["u·(v×w)", "volume"], "solve": c3_triple, "ex": ["1, 0, 0", "0, 2, 0", "1, 1, 3"]},
            {"name": "Plane Through 3 Points", "formula": "normal n = PQ × PR\nn · (r − P) = 0",
             "inputs": ["data P", "data Q", "data R"], "outputs": ["normal", "plane"], "solve": c3_plane, "ex": ["1, 0, 0", "0, 1, 0", "0, 0, 1"]},
            {"name": "Distance from Point to Plane", "formula": "plane a·x + b·y + c·z = d\nD = |a·x₀ + b·y₀ + c·z₀ − d| / √(a² + b² + c²)",
             "inputs": ["data point", "data a,b,c,d"], "outputs": ["D"], "solve": c3_point_plane, "ex": ["1, 2, 3", "2, -1, 2, 4"]},
            {"name": "Partial Derivatives", "formula": "f_x holds y and z still, and so on",
             "inputs": [("f(x,y,z)", "sym")], "outputs": ["f_x", "f_y", "f_z"], "solve": c3_partials, "ex": ["x^2*y + sin(y*z)"]},
            {"name": "Gradient and Directional Derivative", "formula": "∇f = (f_x, f_y, f_z)\nD_u f = ∇f · û\n|∇f| is the steepest rate of change",
             "inputs": [("f", "sym"), "data point", "data direction"], "outputs": ["∇f", "|∇f|", "D_u f"], "solve": c3_gradient, "ex": ["x^2*y", "1, 2", "3, 4"]},
            {"name": "Tangent Plane", "formula": "z = f(a, b) + f_x·(x − a) + f_y·(y − b)",
             "inputs": [("f(x,y)", "sym"), ("a", "sym"), ("b", "sym")], "outputs": ["plane"], "solve": c3_tangent_plane, "ex": ["x^2 + y^2", "1", "2"]},
            {"name": "Critical Points of f(x, y)", "formula": "solve f_x = 0 and f_y = 0\nthen D = f_xx·f_yy − f_xy² at each point",
             "inputs": [("f(x,y)", "sym")], "outputs": ["points"], "solve": c3_critical, "ex": ["x^3 - 3*x + y^2"]},
            {"name": "Second Derivative Test", "formula": "D = f_xx·f_yy − f_xy²\nD > 0 and f_xx > 0: local min\nD > 0 and f_xx < 0: local max\nD < 0: saddle point",
             "inputs": [("f(x,y)", "sym"), ("a", "sym"), ("b", "sym")], "outputs": ["f_xx", "f_yy", "f_xy", "D", "type"], "solve": c3_second, "ex": ["x^2 - y^2", "0", "0"]},
            {"name": "Double Integral", "formula": "∫ ∫ f(x, y) dy dx\ninside: y from the low curve to the high curve\noutside: x from a to b",
             "inputs": [("f(x,y)", "sym"), ("y low", "sym"), ("y high", "sym"), ("x low", "sym"), ("x high", "sym")], "outputs": ["∫∫"],
             "solve": c3_double, "ex": ["x*y", "0", "x", "0", "1"]},
            {"name": "Triple Integral", "formula": "∫ ∫ ∫ f(x, y, z) dz dy dx",
             "inputs": [("f(x,y,z)", "sym"), ("z low", "sym"), ("z high", "sym"), ("y low", "sym"), ("y high", "sym"), ("x low", "sym"), ("x high", "sym")],
             "outputs": ["∫∫∫"], "solve": c3_triple_integral, "ex": ["x*y*z", "0", "1", "0", "1", "0", "1"]},
            {"name": "Double Integral (polar)", "formula": "∫ ∫ f(r, θ) · r dr dθ\ntype θ as t, the extra r is added for you",
             "inputs": [("f(r,t)", "sym"), ("r low", "sym"), ("r high", "sym"), ("t low", "sym"), ("t high", "sym")], "outputs": ["∫∫"],
             "solve": c3_polar_integral, "ex": ["r^2", "0", "2", "0", "2*π"]},
            {"name": "Divergence and Curl", "formula": "F = (P, Q, R)\ndiv F = P_x + Q_y + R_z\ncurl F = (R_y − Q_z, P_z − R_x, Q_x − P_y)",
             "inputs": [("P; Q; R", "syms")], "outputs": ["div F", "curl F"], "solve": c3_div_curl, "ex": ["x*y; y*z; z*x"]},
            {"name": "Line Integral (work)", "formula": "∫ F · dr = ∫ F(r(t)) · r′(t) dt   from a to b",
             "inputs": [("F = P; Q; R", "syms"), ("r(t) = x; y; z", "syms"), ("a", "sym"), ("b", "sym")], "outputs": ["∫ F·dr"],
             "solve": c3_line_integral, "ex": ["-y; x", "cos(t); sin(t)", "0", "2*π"]},
            {"name": "Arc Length of a Curve", "formula": "L = ∫ |r′(t)| dt   from a to b",
             "inputs": [("r(t) = x; y; z", "syms"), "a", "b"], "outputs": ["L"], "solve": c3_curve_length, "ex": ["cos(t); sin(t); t", "0", "2*π"]},
            {"name": "Curvature", "formula": "κ = |r′ × r″| / |r′|³",
             "inputs": [("r(t) = x; y; z", "syms"), "t"], "outputs": ["κ", "speed |r′|"], "solve": c3_curvature, "ex": ["cos(t); sin(t); t", "0"]},
            {"name": "Rectangular to Cylindrical", "formula": "r = √(x² + y²)     θ = tan⁻¹(y / x)     z = z",
             "inputs": ["x", "y", "z"], "outputs": ["r", "θ", "z"], "solve": c3_to_cylindrical, "ex": ["1", "1", "2"]},
            {"name": "Rectangular to Spherical", "formula": "ρ = √(x² + y² + z²)\nθ = tan⁻¹(y / x)     φ = cos⁻¹(z / ρ)",
             "inputs": ["x", "y", "z"], "outputs": ["ρ", "θ", "φ"], "solve": c3_to_spherical, "ex": ["1", "1", "1"]},
            {"name": "Spherical to Rectangular", "formula": "x = ρ·sin φ·cos θ\ny = ρ·sin φ·sin θ\nz = ρ·cos φ",
             "inputs": ["ρ", "θ", "φ"], "outputs": ["x", "y", "z"], "solve": c3_from_spherical, "ex": ["2", "π/4", "π/3"]},
            {"name": "Jacobian", "formula": "x = x(u, v),  y = y(u, v)\nJ = x_u·y_v − x_v·y_u\ndA = |J| du dv",
             "inputs": [("x(u,v); y(u,v)", "syms")], "outputs": ["J"], "solve": c3_jacobian, "ex": ["u*cos(v); u*sin(v)"]},
            {"name": "Chain Rule (several variables)", "formula": "z = f(x, y),  x = x(t),  y = y(t)\ndz/dt = f_x · dx/dt + f_y · dy/dt\n\nz = f(x, y),  x = x(s, t),  y = y(s, t)\n∂z/∂s = f_x · ∂x/∂s + f_y · ∂y/∂s",
             "inputs": []},
            {"name": "Lagrange Multipliers", "formula": "to maximize f subject to g = c\nsolve  ∇f = λ·∇g  together with  g = c\nthen compare f at every solution",
             "inputs": []},
            {"name": "Green, Stokes and Divergence", "formula": "Green:  ∮ P dx + Q dy = ∫∫ (Q_x − P_y) dA\nStokes: ∮ F·dr = ∫∫ (curl F)·n dS\nDivergence: ∯ F·n dS = ∫∫∫ div F dV\n\nF is conservative when curl F = 0,\nthen ∫ F·dr = f(end) − f(start)",
             "inputs": []},
        ],
    },
    "Linear Algebra": {
        "angle": "RAD",
        "keys": [
            [(";", ";"), (",", ","), ("x²", "^2"), ("√", "√("), ("1/x", "1/(")],
            [("π", "π"), ("e", "e"), ("xⁿ", "^"), ("|x|", "abs("), ("x", "x")],
            [("sin", "sin("), ("cos", "cos("), ("tan", "tan("), ("ln", "ln("), ("n!", "fact(")],
        ],
        "formulas": [
            {"name": "Determinant", "formula": "det A, the matrix is invertible when it is not 0\n2×2:  a·d − b·c",
             "inputs": [("A", "matrix")], "outputs": ["det A"], "solve": la_determinant, "ex": ["2,1; 5,3"]},
            {"name": "Inverse", "formula": "A · A⁻¹ = I\n2×2:  1/det · [d, −b; −c, a]",
             "inputs": [("A", "matrix")], "outputs": ["A⁻¹"], "solve": la_inverse, "ex": ["2,1; 5,3"]},
            {"name": "Row Reduce (RREF)", "formula": "reduced row echelon form\nrank = number of pivots",
             "inputs": [("A", "matrix")], "outputs": ["RREF", "rank", "pivot columns"], "solve": la_rref, "ex": ["1,2,3; 4,5,6; 7,8,9"]},
            F_SOLVE_SYSTEM,
            {"name": "Matrix Product", "formula": "(A·B)ᵢⱼ = row i of A · column j of B\nA needs as many columns as B has rows",
             "inputs": [("A", "matrix"), ("B", "matrix")], "outputs": ["A·B"], "solve": lambda a, b: show_matrix(a * b), "ex": ["1,2; 3,4", "0,1; 1,0"]},
            {"name": "Sum and Scalar Multiples", "formula": "a·A + b·B   entry by entry",
             "inputs": [("a", "sym"), ("A", "matrix"), ("b", "sym"), ("B", "matrix")], "outputs": ["a·A + b·B"],
             "solve": lambda a, m, b, n: show_matrix(a * m + b * n), "ex": ["2", "1,2; 3,4", "-1", "0,1; 1,0"]},
            {"name": "Matrix Power", "formula": "Aⁿ = A · A · … · A",
             "inputs": [("A", "matrix"), "n"], "outputs": ["Aⁿ"], "solve": lambda a, n: show_matrix(a ** whole(n)), "ex": ["1,1; 1,0", "10"]},
            {"name": "Transpose and Trace", "formula": "Aᵀ swaps rows and columns\ntrace = sum of the diagonal",
             "inputs": [("A", "matrix")], "outputs": ["Aᵀ", "trace"], "solve": lambda a: (show_matrix(a.T), sym_show(a.trace())), "ex": ["1,2,3; 4,5,6; 7,8,10"]},
            {"name": "Eigenvalues and Eigenvectors", "formula": "A·v = λ·v\nsolve det(A − λI) = 0, then (A − λI)·v = 0",
             "inputs": [("A", "matrix")], "outputs": ["eigen"], "solve": la_eigen, "ex": ["2,0; 1,3"]},
            {"name": "Characteristic Polynomial", "formula": "p(λ) = det(λI − A)",
             "inputs": [("A", "matrix")], "outputs": ["p(λ)"], "solve": la_char_poly, "ex": ["2,0; 1,3"]},
            {"name": "Diagonalize", "formula": "A = P · D · P⁻¹\ncolumns of P are eigenvectors, D holds the eigenvalues",
             "inputs": [("A", "matrix")], "outputs": ["P", "D"], "solve": la_diagonalize, "ex": ["4,1; 2,3"]},
            {"name": "Null Space and Column Space", "formula": "null space: every x with A·x = 0\ncolumn space: everything A·x can reach\nrank + nullity = number of columns",
             "inputs": [("A", "matrix")], "outputs": ["null space basis", "column space basis", "rank", "nullity"], "solve": la_spaces, "ex": ["1,2,3; 2,4,6; 1,0,1"]},
            {"name": "Linear Independence", "formula": "type the vectors as the rows of a matrix\nindependent when rank = number of vectors",
             "inputs": [("vectors", "matrix")], "outputs": ["rank", "verdict"], "solve": la_independent, "ex": ["1,2,3; 4,5,6; 7,8,9"]},
            {"name": "Gram-Schmidt", "formula": "turns the rows into orthonormal vectors\nuₖ = vₖ − Σ proj of vₖ on the earlier u's",
             "inputs": [("vectors", "matrix")], "outputs": ["orthonormal"], "solve": la_gram_schmidt, "ex": ["1,1,0; 1,0,1"]},
            {"name": "Least Squares", "formula": "best x when A·x = b has no exact solution\nx = (AᵀA)⁻¹ · Aᵀb",
             "inputs": [("A", "matrix"), ("b", "matrix")], "outputs": ["x", "error ‖Ax − b‖"], "solve": la_least_squares, "ex": ["1,1; 1,2; 1,3", "1; 2; 2"]},
            F_NORMS, F_DOT, F_CROSS, F_UNIT, F_PROJECTION,
            {"name": "Invertible Matrix Theorem", "formula": "for a square matrix A these all say the same:\nA is invertible\ndet A ≠ 0\nA·x = 0 only for x = 0\nA·x = b has one solution for every b\nthe columns are independent\nrank A = n\n0 is not an eigenvalue",
             "inputs": []},
            {"name": "Vector Spaces", "formula": "subspace: holds 0, closed under + and scalar ·\nspan: every combination c₁v₁ + … + cₖvₖ\nbasis: independent and spans the space\ndimension: number of vectors in a basis\nlinear map: T(u + v) = T(u) + T(v)\n            T(c·u) = c·T(u)\nrank + nullity = dimension of the domain",
             "inputs": []},
            {"name": "Eigen Facts", "formula": "sum of eigenvalues = trace\nproduct of eigenvalues = det\nsymmetric A: real eigenvalues and\n   orthogonal eigenvectors, A = Q·Λ·Qᵀ\ndiagonalizable when there are n\n   independent eigenvectors\nAᵏ = P·Dᵏ·P⁻¹",
             "inputs": []},
        ],
    },
    "Differential Equations": {
        "angle": "RAD",
        "keys": [
            [("x", "x"), ("y", "y"), ("t", "t"), ("s", "s"), (",", ",")],
            [("sin", "sin("), ("cos", "cos("), ("eˣ", "e^("), ("ln", "ln("), ("√", "√(")],
            [("x²", "^2"), ("xⁿ", "^"), ("π", "π"), ("e", "e"), (";", ";")],
        ],
        "formulas": [
            {"name": "First Order (general solution)", "formula": "y′ = f(x, y)\ntype the right side, C1 is the free constant",
             "inputs": [("f(x,y)", "sym")], "outputs": ["solution", "type"], "solve": de_first, "ex": ["x*y"]},
            {"name": "First Order (initial value)", "formula": "y′ = f(x, y)   with   y(x₀) = y₀",
             "inputs": [("f(x,y)", "sym"), ("x₀", "sym"), ("y₀", "sym")], "outputs": ["solution"], "solve": de_first_ivp, "ex": ["x*y", "0", "2"]},
            {"name": "Second Order Linear", "formula": "a·y″ + b·y′ + c·y = g(x)\nconstant a, b, c.  type 0 for g if homogeneous",
             "inputs": [("a", "sym"), ("b", "sym"), ("c", "sym"), ("g(x)", "sym")], "outputs": ["solution"], "solve": de_second, "ex": ["1", "-3", "2", "e^(3*x)"]},
            {"name": "Second Order (initial value)", "formula": "a·y″ + b·y′ + c·y = g(x)\nwith y(x₀) and y′(x₀) given",
             "inputs": [("a", "sym"), ("b", "sym"), ("c", "sym"), ("g(x)", "sym"), ("x₀", "sym"), ("y(x₀)", "sym"), ("y′(x₀)", "sym")],
             "outputs": ["solution"], "solve": de_second_ivp, "ex": ["1", "0", "4", "0", "0", "1", "0"]},
            {"name": "Characteristic Equation", "formula": "a·r² + b·r + c = 0\ntwo real roots:  C1·e^(r₁x) + C2·e^(r₂x)\nrepeated root:   (C1 + C2·x)·e^(rx)\ncomplex α ± βi:  e^(αx)·(C1·cos βx + C2·sin βx)",
             "inputs": ["a", "b", "c"], "outputs": ["roots", "solution"], "solve": de_characteristic, "ex": ["1", "2", "5"]},
            F_NUMERIC_ODE,
            {"name": "Integrating Factor", "formula": "y′ + P(x)·y = Q(x)\nμ(x) = e^(∫ P(x) dx)\ny = (1/μ) · ∫ μ·Q dx",
             "inputs": [("P(x)", "sym")], "outputs": ["μ(x)"], "solve": de_integrating_factor, "ex": ["2/x"]},
            {"name": "Exact Equation", "formula": "M dx + N dy = 0\nexact when M_y = N_x\nthen F(x, y) = C with F_x = M, F_y = N",
             "inputs": [("M(x,y)", "sym"), ("N(x,y)", "sym")], "outputs": ["M_y", "N_x", "verdict", "solution"], "solve": de_exact, "ex": ["2*x*y", "x^2 + 3*y^2"]},
            {"name": "Wronskian", "formula": "W = det of the functions and their derivatives\nW ≠ 0 means they are independent",
             "inputs": [("functions", "syms")], "outputs": ["W", "verdict"], "solve": de_wronskian, "ex": ["e^x; e^(2*x)"]},
            {"name": "Laplace Transform", "formula": "F(s) = ∫ e^(−st)·f(t) dt   from 0 to ∞",
             "inputs": [("f(t)", "sym")], "outputs": ["F(s)"], "solve": de_laplace, "ex": ["t*e^(-2*t)"]},
            {"name": "Inverse Laplace Transform", "formula": "f(t) from F(s), for t > 0",
             "inputs": [("F(s)", "sym")], "outputs": ["f(t)"], "solve": de_inverse_laplace, "ex": ["1/(s^2 + 4)"]},
            {"name": "2×2 Linear System", "formula": "x′ = a·x + b·y\ny′ = c·x + d·y\nthe eigenvalues decide what the origin does",
             "inputs": ["a", "b", "c", "d"], "outputs": ["eigenvalues", "trace", "det", "type"], "solve": de_system, "ex": ["1", "2", "3", "2"]},
            {"name": "Fourier Series", "formula": "f(x) on −L to L\na₀/2 + Σ aₙ·cos(nπx/L) + bₙ·sin(nπx/L)\naₙ = 1/L · ∫ f·cos(nπx/L) dx",
             "inputs": [("f(x)", "sym"), ("L", "sym"), "terms"], "outputs": ["series"], "solve": de_fourier, "ex": ["x", "π", "3"]},
            {"name": "Exponential Growth and Decay", "formula": "y′ = k·y     y = y₀·e^(k·t)\ndoubling time or half life = ln 2 / |k|",
             "inputs": ["y₀", "k", "t"], "outputs": ["y(t)", "doubling / half life"], "solve": de_growth, "ex": ["100", "-0.05", "10"]},
            {"name": "Rate from Two Measurements", "formula": "k = ln(y₁ / y₀) / t",
             "inputs": ["y₀", "y₁", "t"], "outputs": ["k", "doubling / half life"], "solve": de_rate, "ex": ["100", "50", "5730"]},
            {"name": "Newton's Law of Cooling", "formula": "T′ = −k·(T − Tₛ)\nT(t) = Tₛ + (T₀ − Tₛ)·e^(−k·t)",
             "inputs": ["Tₛ", "T₀", "k", "t"], "outputs": ["T(t)"], "solve": lambda ts, t0, k, t: ts + (t0 - ts) * math.exp(-k * t), "ex": ["20", "90", "0.1", "15"]},
            {"name": "Logistic Growth", "formula": "P′ = r·P·(1 − P/K)\nP(t) = K / (1 + (K − P₀)/P₀ · e^(−r·t))",
             "inputs": ["K", "P₀", "r", "t"], "outputs": ["P(t)"], "solve": de_logistic, "ex": ["1000", "50", "0.3", "10"]},
            {"name": "Spring and Damper", "formula": "m·x″ + c·x′ + k·x = 0\nω₀ = √(k/m)     ζ = c / (2·√(m·k))",
             "inputs": ["m", "c", "k"], "outputs": ["ω₀", "damping ratio ζ", "type", "damped ω"], "solve": de_spring, "ex": ["1", "2", "10"]},
            {"name": "First Order Methods", "formula": "separable:  dy/g(y) = f(x) dx, integrate both\nlinear:     y′ + P·y = Q, integrating factor\nexact:      M dx + N dy = 0 with M_y = N_x\nBernoulli:  y′ + P·y = Q·yⁿ, let v = y^(1−n)\nhomogeneous: y′ = F(y/x), let v = y/x",
             "inputs": []},
            {"name": "Undetermined Coefficients", "formula": "guess y_p from the shape of g(x):\npolynomial degree n → polynomial degree n\ne^(kx)             → A·e^(kx)\nsin kx or cos kx   → A·cos kx + B·sin kx\nmultiply the guess by x when it already\nsolves the homogeneous equation",
             "inputs": []},
            {"name": "Variation of Parameters", "formula": "y″ + p·y′ + q·y = g,  y₁ and y₂ solve g = 0\ny_p = −y₁·∫ y₂·g / W dx + y₂·∫ y₁·g / W dx\nW = y₁·y₂′ − y₂·y₁′",
             "inputs": []},
            {"name": "Laplace Table", "formula": "1          →  1/s\ntⁿ         →  n! / sⁿ⁺¹\ne^(at)     →  1 / (s − a)\nsin bt     →  b / (s² + b²)\ncos bt     →  s / (s² + b²)\ne^(at)f(t) →  F(s − a)\ny′         →  s·Y − y(0)\ny″         →  s²·Y − s·y(0) − y′(0)",
             "inputs": []},
            {"name": "Partial Differential Equations", "formula": "heat:     u_t = k·u_xx\nwave:     u_tt = c²·u_xx\nLaplace:  u_xx + u_yy = 0\n\nseparation of variables: try u = X(x)·T(t),\nsolve the two ordinary equations, then build\nthe answer as a Fourier series",
             "inputs": []},
        ],
    },
    "Statistics": {
        "angle": "DEG",
        "keys": [
            [("μ", "μ("), ("σ", "σ("), ("s", "s("), ("Σ", "Σ("), (",", ",")],
            [("med", "med("), ("s²", "var("), ("n!", "fact("), ("nCr", "ncr("), ("nPr", "npr(")],
            [("Φ", "Φ("), ("Φ⁻¹", "invnorm("), ("√", "√("), ("x²", "^2"), ("xⁿ", "^")],
        ],
        "formulas": [
            {"name": "Describe Data", "formula": "n, mean x̄, sample s, population σ, median",
             "inputs": ["data"], "outputs": ["n", "x̄", "s", "σ", "median"], "solve": stat_describe, "ex": ["2, 4, 4, 5, 7, 9"], "graph": graph_box},
            {"name": "Five Number Summary", "formula": "min, Q₁, median, Q₃, max\nIQR = Q₃ − Q₁",
             "inputs": ["data"], "outputs": ["min", "Q₁", "median", "Q₃", "max", "IQR"], "solve": stat_five, "ex": ["2, 4, 4, 5, 7, 9"], "graph": graph_box},
            {"name": "Z-Score", "formula": "z = (x − μ) / σ",
             "inputs": ["x", "μ", "σ"], "outputs": ["z"], "solve": lambda x, mu, sigma: (x - mu) / sigma, "ex": ["85", "70", "10"]},
            F_NORMAL,
            {"name": "Standard Error", "formula": "SE = s / √n",
             "inputs": ["s", "n"], "outputs": ["SE"], "solve": lambda s, n: s / math.sqrt(n), "ex": ["12", "36"]},
            {"name": "Confidence Interval (z)", "formula": "x̄ ± z · σ / √n",
             "inputs": ["x̄", "z", "σ", "n"], "outputs": ["low", "high", "margin E"], "solve": stat_confidence, "ex": ["50", "1.96", "8", "64"]},
            {"name": "Confidence Interval (t)", "formula": "x̄ ± t* · s / √n   with n − 1 degrees of freedom\nconfidence as a decimal, like 0.95",
             "inputs": ["x̄", "s", "n", "confidence"], "outputs": ["low", "high", "margin E", "t*"], "solve": stat_confidence_t, "ex": ["50", "8", "16", "0.95"]},
            {"name": "Confidence Interval (proportion)", "formula": "p̂ ± z · √( p̂(1 − p̂) / n )",
             "inputs": ["p̂", "z", "n"], "outputs": ["low", "high", "margin E"], "solve": stat_proportion, "ex": ["0.6", "1.96", "400"]},
            {"name": "Sample Size", "formula": "n = (z · σ / E)²   round the answer up",
             "inputs": ["z", "σ", "E"], "outputs": ["n"], "solve": lambda z, sigma, error: (z * sigma / error) ** 2, "ex": ["1.96", "15", "3"]},
            {"name": "z Test", "formula": "z = (x̄ − μ₀) / (σ / √n)",
             "inputs": ["x̄", "μ₀", "σ", "n"], "outputs": ["z", "p one tail", "p two tails"], "solve": stat_z_test, "ex": ["52", "50", "8", "64"]},
            {"name": "t Test", "formula": "t = (x̄ − μ₀) / (s / √n)\ndegrees of freedom = n − 1",
             "inputs": ["x̄", "μ₀", "s", "n"], "outputs": ["t", "df", "p one tail", "p two tails"], "solve": stat_t_test, "ex": ["52", "50", "8", "25"]},
            {"name": "Two Sample t Test", "formula": "t = (x̄₁ − x̄₂) / √( s₁²/n₁ + s₂²/n₂ )\nWelch's version, the spreads need not match",
             "inputs": ["x̄₁", "s₁", "n₁", "x̄₂", "s₂", "n₂"], "outputs": ["t", "df", "p two tails"], "solve": stat_two_sample, "ex": ["52", "8", "25", "47", "9", "30"]},
            {"name": "Two Proportion z Test", "formula": "z = (p̂₁ − p̂₂) / √( p̂(1 − p̂)(1/n₁ + 1/n₂) )\np̂ is the pooled proportion",
             "inputs": ["x₁", "n₁", "x₂", "n₂"], "outputs": ["z", "p two tails", "pooled p̂"], "solve": stat_two_proportions, "ex": ["45", "100", "30", "100"]},
            {"name": "t Curve Probability", "formula": "area under a t curve with df degrees of freedom",
             "inputs": ["t", "df"], "outputs": ["left of t", "right of t", "two tails"], "solve": stat_t_probability, "ex": ["2.1", "15"]},
            {"name": "t Critical Value", "formula": "the t* that holds the middle of the curve\nconfidence as a decimal, like 0.95",
             "inputs": ["confidence", "df"], "outputs": ["t*"], "solve": lambda confidence, df: t_inv((1 + confidence) / 2, df), "ex": ["0.95", "15"]},
            {"name": "Chi-Square Probability", "formula": "area under a chi-square curve with df degrees of freedom",
             "inputs": ["χ²", "df"], "outputs": ["right of χ²", "left of χ²"], "solve": stat_chi_probability, "ex": ["7.81", "3"]},
            {"name": "Chi-Square Critical Value", "formula": "the value with area α to its right",
             "inputs": ["α", "df"], "outputs": ["χ²"], "solve": stat_chi_critical, "ex": ["0.05", "3"]},
            {"name": "Goodness of Fit", "formula": "χ² = Σ (observed − expected)² / expected\ndf = categories − 1",
             "inputs": ["data observed", "data expected"], "outputs": ["χ²", "df", "p"], "solve": stat_goodness, "ex": ["18, 22, 20, 40", "25, 25, 25, 25"]},
            {"name": "One Way ANOVA", "formula": "F = variation between groups / variation inside groups\ntype the groups with ; between them",
             "inputs": [("groups", "groups")], "outputs": ["F", "df between", "df within", "p"], "solve": stat_anova, "ex": ["4, 5, 6; 7, 8, 9; 5, 6, 10"]},
            F_BINOMIAL,
            {"name": "Binomial Mean and Std Dev", "formula": "μ = n·p     σ = √( n·p·(1 − p) )",
             "inputs": ["n", "p"], "outputs": ["μ", "σ"], "solve": lambda n, p: (n * p, math.sqrt(n * p * (1 - p))), "ex": ["50", "0.3"]},
            F_POISSON, F_EXPECTED,
            {"name": "Correlation and Regression", "formula": "ŷ = a + b·x     r = correlation",
             "inputs": ["data x", "data y"], "outputs": ["r", "r²", "slope b", "intercept a"], "solve": stat_regression, "ex": ["1, 2, 3, 4, 5", "2, 4, 5, 4, 5"], "graph": graph_scatter},
        ],
    },
    "Probability": {
        "angle": "DEG",
        "keys": [
            [("n!", "fact("), ("nCr", "ncr("), ("nPr", "npr("), ("Φ", "Φ("), ("Φ⁻¹", "invnorm(")],
            [("μ", "μ("), ("σ", "σ("), ("s", "s("), ("Σ", "Σ("), (",", ",")],
            [("ln", "ln("), ("eˣ", "e^("), ("√", "√("), ("x²", "^2"), ("xⁿ", "^")],
        ],
        "formulas": [
            {"name": "Two Events", "formula": "P(A ∪ B) = P(A) + P(B) − P(A ∩ B)\nP(A | B) = P(A ∩ B) / P(B)\nindependent when P(A ∩ B) = P(A)·P(B)",
             "inputs": ["P(A)", "P(B)", "P(A ∩ B)"], "outputs": ["P(A ∪ B)", "P(A | B)", "P(B | A)", "independent"], "solve": prob_two_events, "ex": ["0.5", "0.4", "0.2"]},
            {"name": "Bayes' Theorem", "formula": "P(A|B) = P(B|A)·P(A) / P(B)\nP(B) = P(B|A)·P(A) + P(B|not A)·P(not A)",
             "inputs": ["P(A)", "P(B|A)", "P(B|not A)"], "outputs": ["P(A|B)", "P(B)"], "solve": prob_bayes, "ex": ["0.01", "0.95", "0.05"]},
            {"name": "At Least One", "formula": "P(at least one) = 1 − (1 − p)ⁿ",
             "inputs": ["p", "n"], "outputs": ["P(at least one)", "P(none)"], "solve": lambda p, n: (1 - (1 - p) ** n, (1 - p) ** n), "ex": ["0.1", "10"]},
            {"name": "Counting", "formula": "ordered, no repeats:    nPk = n! / (n − k)!\nunordered, no repeats:  nCk = n! / (k!(n − k)!)\nordered, repeats:       nᵏ\nunordered, repeats:     C(n + k − 1, k)",
             "inputs": ["n", "k"], "outputs": ["nPk", "nCk", "nᵏ", "with repeats"], "solve": disc_counting, "ex": ["10", "3"]},
            F_BINOMIAL, F_POISSON,
            {"name": "Geometric", "formula": "P(first success on try k) = (1 − p)ᵏ⁻¹ · p\nmean = 1/p     variance = (1 − p)/p²",
             "inputs": ["p", "k"], "outputs": ["P(X = k)", "P(X ≤ k)", "mean", "variance"], "solve": prob_geometric, "ex": ["0.2", "3"]},
            {"name": "Negative Binomial", "formula": "P(r-th success on try k) = C(k − 1, r − 1)·pʳ·(1 − p)ᵏ⁻ʳ",
             "inputs": ["r", "p", "k"], "outputs": ["P(X = k)", "mean", "variance"], "solve": prob_negative_binomial, "ex": ["3", "0.5", "5"]},
            {"name": "Hypergeometric", "formula": "draw n from N without putting back, K are good\nP(X = k) = C(K, k)·C(N − K, n − k) / C(N, n)",
             "inputs": ["N", "K", "n", "k"], "outputs": ["P(X = k)", "P(X ≤ k)", "mean"], "solve": prob_hypergeometric, "ex": ["52", "13", "5", "2"]},
            F_NORMAL,
            {"name": "Uniform", "formula": "X spread evenly from a to b\nP(c < X < d) = (d − c) / (b − a)\nmean = (a + b)/2     variance = (b − a)²/12",
             "inputs": ["a", "b", "c", "d"], "outputs": ["P(c < X < d)", "mean", "variance"], "solve": prob_uniform, "ex": ["0", "10", "2", "5"]},
            {"name": "Exponential", "formula": "f(x) = λ·e^(−λx)\nP(a < X < b) = e^(−λa) − e^(−λb)\nmean = sd = 1/λ",
             "inputs": ["λ", "a", "b"], "outputs": ["P(a < X < b)", "mean", "sd"], "solve": prob_exponential, "ex": ["0.5", "1", "3"]},
            {"name": "Normal Approximation to Binomial", "formula": "X ≈ Normal(n·p, n·p·(1 − p))\nwith the ± 0.5 continuity correction",
             "inputs": ["n", "p", "k"], "outputs": ["P(X ≤ k)", "P(X ≥ k)", "μ", "σ"], "solve": prob_normal_approx, "ex": ["100", "0.5", "55"]},
            F_EXPECTED,
            {"name": "Covariance and Correlation", "formula": "Cov(X, Y) = E[(X − μ_x)(Y − μ_y)]\nρ = Cov(X, Y) / (σ_x·σ_y)",
             "inputs": ["data x", "data y"], "outputs": ["covariance", "ρ"], "solve": prob_covariance, "ex": ["1, 2, 3, 4", "2, 4, 5, 9"]},
            {"name": "Variance of a Sum", "formula": "Var(aX + bY) = a²σ_x² + b²σ_y² + 2ab·ρ·σ_x·σ_y",
             "inputs": ["a", "σ_x", "b", "σ_y", "ρ"], "outputs": ["variance", "sd"], "solve": prob_sum, "ex": ["1", "3", "1", "4", "0"]},
            {"name": "Central Limit Theorem", "formula": "x̄ ≈ Normal(μ, σ²/n)\nSE = σ / √n",
             "inputs": ["μ", "σ", "n", "a", "b"], "outputs": ["SE", "P(a < x̄ < b)"], "solve": prob_clt, "ex": ["100", "15", "36", "95", "105"]},
            {"name": "Tail Bounds", "formula": "Markov (X ≥ 0):  P(X ≥ a) ≤ E[X] / a\nChebyshev:  P(|X − μ| ≥ k·σ) ≤ 1 / k²",
             "inputs": ["E[X]", "a", "k"], "outputs": ["Markov bound", "Chebyshev bound"], "solve": lambda mean, a, k: (mean / a, 1 / k ** 2), "ex": ["10", "40", "2"]},
            {"name": "Distribution Summary", "formula": "            mean      variance\nBernoulli   p         p(1 − p)\nbinomial    np        np(1 − p)\ngeometric   1/p       (1 − p)/p²\nPoisson     λ         λ\nuniform     (a+b)/2   (b − a)²/12\nexponential 1/λ       1/λ²\nnormal      μ         σ²",
             "inputs": []},
            {"name": "Laws of Expectation", "formula": "E[aX + bY] = a·E[X] + b·E[Y]   always\nVar(X) = E[X²] − E[X]²\nVar(aX + b) = a²·Var(X)\nE[X] = E[ E[X|Y] ]\nVar(X) = E[Var(X|Y)] + Var(E[X|Y])\nmoment generating function: M(t) = E[e^(tX)]\n   E[Xⁿ] = n-th derivative of M at 0",
             "inputs": []},
        ],
    },
    "Discrete Math": {
        "angle": "DEG",
        "keys": KEYS_COUNTING,
        "formulas": [
            {"name": "Truth Table", "formula": "use single letters and:  and, or, not, xor, ->, <->\nlike  (p and q) -> not r",
             "inputs": [("statement", "text")], "outputs": ["table", "kind"], "solve": disc_truth, "ex": ["(p and q) -> r"]},
            {"name": "Counting", "formula": "ordered, no repeats:    nPk = n! / (n − k)!\nunordered, no repeats:  nCk = n! / (k!(n − k)!)\nordered, repeats:       nᵏ\nunordered, repeats:     C(n + k − 1, k)",
             "inputs": ["n", "k"], "outputs": ["nPk", "nCk", "nᵏ", "with repeats"], "solve": disc_counting, "ex": ["10", "3"]},
            {"name": "Arrangements with Repeated Items", "formula": "n! / (n₁! · n₂! · … )\nlike the letters of MISSISSIPPI: 1, 4, 4, 2",
             "inputs": ["data counts"], "outputs": ["ways"], "solve": disc_multinomial, "ex": ["1, 4, 4, 2"]},
            {"name": "Stars and Bars", "formula": "ways to put n identical items in k boxes\nC(n + k − 1, k − 1)",
             "inputs": ["n", "k"], "outputs": ["ways"], "solve": lambda n, k: math.comb(whole(n) + whole(k) - 1, whole(k) - 1), "ex": ["10", "3"]},
            {"name": "Pigeonhole Principle", "formula": "n items in k boxes:\nsome box holds at least ⌈n / k⌉",
             "inputs": ["n", "k"], "outputs": ["at least"], "solve": lambda n, k: math.ceil(whole(n) / whole(k)), "ex": ["100", "12"]},
            {"name": "Inclusion-Exclusion", "formula": "|A ∪ B ∪ C| = |A| + |B| + |C|\n  − |A∩B| − |A∩C| − |B∩C| + |A∩B∩C|\ntype 0 for C to use just two sets",
             "inputs": ["|A|", "|B|", "|C|", "|A∩B|", "|A∩C|", "|B∩C|", "|A∩B∩C|"], "outputs": ["|A ∪ B ∪ C|"], "solve": disc_inclusion,
             "ex": ["30", "25", "20", "10", "8", "6", "3"]},
            {"name": "Derangements", "formula": "arrangements where nothing stays in place\n!n = n! · Σ (−1)ᵏ / k!",
             "inputs": ["n"], "outputs": ["!n"], "solve": disc_derangements, "ex": ["5"]},
            {"name": "Fibonacci and Catalan", "formula": "Fₙ = Fₙ₋₁ + Fₙ₋₂,  F₀ = 0, F₁ = 1\nCₙ = C(2n, n) / (n + 1)",
             "inputs": ["n"], "outputs": ["Fₙ", "Cₙ"], "solve": lambda n: (disc_fibonacci(n), math.comb(2 * whole(n), whole(n)) // (whole(n) + 1)), "ex": ["10"]},
            {"name": "Sums of Powers", "formula": "Σ k = n(n + 1)/2\nΣ k² = n(n + 1)(2n + 1)/6\nΣ k³ = (n(n + 1)/2)²",
             "inputs": ["n"], "outputs": ["Σ k", "Σ k²", "Σ k³"], "solve": disc_sums, "ex": ["100"]},
            {"name": "Linear Recurrence", "formula": "aₙ = p·aₙ₋₁ + q·aₙ₋₂\ncharacteristic equation: r² = p·r + q\naₙ = A·r₁ⁿ + B·r₂ⁿ",
             "inputs": ["p", "q", "a₀", "a₁", "n"], "outputs": ["aₙ", "roots"], "solve": disc_recurrence, "ex": ["1", "1", "0", "1", "10"]},
            {"name": "GCD and LCM", "formula": "Euclid: gcd(a, b) = gcd(b, a mod b)\nlcm(a, b) = a·b / gcd(a, b)\nBézout: a·x + b·y = gcd(a, b)",
             "inputs": ["a", "b"], "outputs": ["gcd", "lcm", "Bézout"], "solve": disc_gcd, "ex": ["252", "198"]},
            {"name": "Modular Arithmetic", "formula": "a = q·n + r   with 0 ≤ r < n\na mod n = r",
             "inputs": ["a", "n"], "outputs": ["a mod n", "quotient"], "solve": disc_mod, "ex": ["-17", "5"]},
            {"name": "Base Conversion", "formula": "rewrites a whole number in another base (2 to 36)\nletters stand for digits above 9",
             "inputs": [("number", "text"), "from base", "to base"], "outputs": ["converted", "in base 10"], "solve": disc_base, "ex": ["255", "10", "2"]},
            {"name": "Graph Basics", "formula": "handshake: sum of degrees = 2·E\ncomplete graph Kₙ has n(n − 1)/2 edges\nplanar (Euler): V − E + F = 2\na tree on n vertices has n − 1 edges",
             "inputs": ["V", "E"], "outputs": ["sum of degrees", "average degree", "edges if complete", "faces if planar"], "solve": disc_graph, "ex": ["6", "9"]},
            {"name": "Logic Laws", "formula": "De Morgan:  not(p and q) = not p or not q\n            not(p or q) = not p and not q\nimplication: p -> q = not p or q\ncontrapositive: p -> q = not q -> not p\ndistributive: p and (q or r)\n            = (p and q) or (p and r)\nnot(for all x, P) = there is x, not P",
             "inputs": []},
            {"name": "Set Identities", "formula": "A ∪ (B ∩ C) = (A ∪ B) ∩ (A ∪ C)\nA ∩ (B ∪ C) = (A ∩ B) ∪ (A ∩ C)\n(A ∪ B)ᶜ = Aᶜ ∩ Bᶜ\n(A ∩ B)ᶜ = Aᶜ ∪ Bᶜ\n|power set of A| = 2^|A|\n|A × B| = |A|·|B|",
             "inputs": []},
            {"name": "Proof Methods", "formula": "direct: assume p, reason to q\ncontrapositive: assume not q, reach not p\ncontradiction: assume p and not q,\n   reach something impossible\ninduction: prove the base case, then\n   show case k forces case k + 1\nstrong induction: use every case up to k\ncounterexample: one case that fails",
             "inputs": []},
            {"name": "Relations and Functions", "formula": "reflexive: a ~ a\nsymmetric: a ~ b gives b ~ a\ntransitive: a ~ b and b ~ c give a ~ c\nequivalence relation: all three\ninjective: f(a) = f(b) forces a = b\nsurjective: every y is some f(x)\nbijective: both, so f has an inverse\nf = O(g): |f| ≤ C·|g| for large n",
             "inputs": []},
        ],
    },
    "Number Theory & Algebra": {
        "angle": "DEG",
        "keys": KEYS_COUNTING,
        "formulas": [
            {"name": "Prime Check", "formula": "is n prime, and which primes sit next to it",
             "inputs": ["n"], "outputs": ["n is", "prime before", "prime after"], "solve": nt_prime, "ex": ["97"]},
            {"name": "Prime Factorization", "formula": "every whole number above 1 is a product\nof primes in exactly one way",
             "inputs": ["n"], "outputs": ["factors"], "solve": nt_factor, "ex": ["360"]},
            {"name": "Divisors and Euler's φ", "formula": "n = p₁^a₁ · p₂^a₂ · …\nnumber of divisors = (a₁ + 1)(a₂ + 1)…\nφ(n) = n · Π (1 − 1/p)",
             "inputs": ["n"], "outputs": ["how many", "their sum", "φ(n)", "divisors"], "solve": nt_divisors, "ex": ["360"]},
            {"name": "Primes up to n", "formula": "π(n) counts the primes ≤ n\nprime number theorem: π(n) ≈ n / ln n",
             "inputs": ["n"], "outputs": ["π(n)", "largest", "n / ln n"], "solve": nt_count_primes, "ex": ["1000"]},
            {"name": "GCD and LCM", "formula": "Euclid: gcd(a, b) = gcd(b, a mod b)\nBézout: a·x + b·y = gcd(a, b)",
             "inputs": ["a", "b"], "outputs": ["gcd", "lcm", "Bézout"], "solve": disc_gcd, "ex": ["252", "198"]},
            {"name": "Modular Inverse", "formula": "the x with a·x ≡ 1 (mod n)\nexists only when gcd(a, n) = 1",
             "inputs": ["a", "n"], "outputs": ["a⁻¹ mod n"], "solve": disc_inverse, "ex": ["7", "26"]},
            {"name": "Modular Power", "formula": "aᵏ mod n   by repeated squaring",
             "inputs": ["a", "k", "n"], "outputs": ["aᵏ mod n"], "solve": disc_power, "ex": ["7", "222", "1000"]},
            {"name": "Linear Congruence", "formula": "a·x ≡ b (mod n)\nsolvable when gcd(a, n) divides b,\nthen there are gcd(a, n) solutions",
             "inputs": ["a", "b", "n"], "outputs": ["x", "how many"], "solve": nt_congruence, "ex": ["6", "4", "10"]},
            {"name": "Chinese Remainder Theorem", "formula": "x ≡ r₁ (mod n₁),  x ≡ r₂ (mod n₂), …\none answer modulo the lcm of the n's",
             "inputs": ["data remainders", "data moduli"], "outputs": ["x", "modulo"], "solve": nt_crt, "ex": ["2, 3, 2", "3, 5, 7"]},
            {"name": "Linear Diophantine Equation", "formula": "a·x + b·y = c  in whole numbers\nsolvable when gcd(a, b) divides c",
             "inputs": ["a", "b", "c"], "outputs": ["one solution", "all solutions"], "solve": nt_diophantine, "ex": ["12", "18", "30"]},
            {"name": "Order and Primitive Roots", "formula": "order of a: smallest k with aᵏ ≡ 1 (mod n)\na is a primitive root when its order is φ(n)",
             "inputs": ["a", "n"], "outputs": ["order", "φ(n)", "primitive root"], "solve": nt_order, "ex": ["3", "7"]},
            {"name": "Smallest Primitive Root", "formula": "exists for n = 1, 2, 4, pᵏ and 2·pᵏ",
             "inputs": ["n"], "outputs": ["root"], "solve": nt_primitive_root, "ex": ["23"]},
            {"name": "Quadratic Residues", "formula": "Legendre symbol (a/p) = a^((p − 1)/2) mod p\n1: a is a square mod p,  −1: it is not",
             "inputs": ["a", "p"], "outputs": ["(a/p)", "squares mod p"], "solve": nt_residues, "ex": ["5", "11"]},
            {"name": "Units Modulo n", "formula": "the numbers with gcd(a, n) = 1\nthey form a group of size φ(n)",
             "inputs": ["n"], "outputs": ["how many", "units", "cyclic"], "solve": aa_units, "ex": ["12"]},
            {"name": "Cyclic Group Zₙ", "formula": "in Zₙ under addition:\norder of k = n / gcd(n, k)\nZₙ has φ(n) generators",
             "inputs": ["n", "k"], "outputs": ["order of k", "subgroup <k>", "generators of Zₙ"], "solve": aa_cyclic, "ex": ["12", "8"]},
            {"name": "Subgroups of Zₙ", "formula": "exactly one subgroup for every divisor d of n",
             "inputs": ["n"], "outputs": ["how many", "subgroups"], "solve": aa_subgroups, "ex": ["12"]},
            {"name": "Permutation", "formula": "type where 1, 2, 3, … are sent\norder = lcm of the cycle lengths\neven or odd by the number of swaps",
             "inputs": ["data sends to"], "outputs": ["cycles", "order", "sign"], "solve": aa_permutation, "ex": ["2, 3, 1, 5, 4"]},
            {"name": "Compose Permutations", "formula": "σ ∘ τ does τ first and then σ",
             "inputs": ["data σ", "data τ"], "outputs": ["σ ∘ τ", "cycles"], "solve": aa_compose, "ex": ["2, 3, 1", "2, 1, 3"]},
            {"name": "Classic Theorems", "formula": "Fermat: a^(p − 1) ≡ 1 (mod p),  p ∤ a\nEuler:  a^φ(n) ≡ 1 (mod n),  gcd(a, n) = 1\nWilson: (p − 1)! ≡ −1 (mod p)\nfundamental theorem of arithmetic:\n   prime factorizations are unique",
             "inputs": []},
            {"name": "Groups", "formula": "a set with one operation that is\n  closed, associative, has an identity e,\n  and gives every element an inverse\nabelian: a·b = b·a\nsubgroup: a subset that is itself a group\nLagrange: |H| divides |G|\n  so the order of an element divides |G|\ncyclic: generated by one element",
             "inputs": []},
            {"name": "Homomorphisms", "formula": "φ(a·b) = φ(a)·φ(b)\nkernel: everything sent to e, a normal subgroup\nisomorphism: a bijective homomorphism\nfirst isomorphism theorem:\n   G / ker φ ≅ image of φ\nnormal subgroup N: g·N·g⁻¹ = N\nquotient group G/N: the cosets of N",
             "inputs": []},
            {"name": "Rings and Fields", "formula": "ring: abelian group under +, with an\n   associative · that distributes over +\nintegral domain: a·b = 0 forces a = 0 or b = 0\nfield: every nonzero element has an inverse\nZₙ is a field exactly when n is prime\nideal I: closed under + and r·I ⊆ I\nR / I is a field when I is maximal",
             "inputs": []},
        ],
    },
    "Numerical Analysis": {
        "angle": "RAD",
        "keys": KEYS_CALCULUS,
        "formulas": [
            {"name": "Bisection", "formula": "f(a) and f(b) have opposite signs\nkeep the half where the sign still changes\nerror after n steps ≤ (b − a) / 2ⁿ",
             "inputs": ["f(x)", "a", "b", "tolerance"], "outputs": ["root", "steps", "f(root)"], "solve": num_bisection, "ex": ["x^3 - x - 2", "1", "2", "0.000001"]},
            F_NEWTON,
            {"name": "Secant Method", "formula": "xₙ₊₁ = xₙ − f(xₙ)·(xₙ − xₙ₋₁) / (f(xₙ) − f(xₙ₋₁))",
             "inputs": ["f(x)", "x₀", "x₁"], "outputs": ["root", "steps"], "solve": num_secant, "ex": ["x^3 - x - 2", "1", "2"]},
            {"name": "Fixed Point Iteration", "formula": "xₙ₊₁ = g(xₙ)   until it stops moving\nconverges when |g′(x)| < 1 near the answer",
             "inputs": [("g(x)", "fn:x"), "x₀"], "outputs": ["fixed point", "steps"], "solve": num_fixed_point, "ex": ["cos(x)", "1"]},
            {"name": "Absolute and Relative Error", "formula": "absolute = |true − approx|\nrelative = absolute / |true|",
             "inputs": ["true", "approx"], "outputs": ["absolute", "relative", "percent"], "solve": num_error, "ex": ["π", "22/7"]},
            {"name": "Finite Differences", "formula": "forward:  (f(a + h) − f(a)) / h        error O(h)\nbackward: (f(a) − f(a − h)) / h        error O(h)\ncentral:  (f(a + h) − f(a − h)) / 2h   error O(h²)",
             "inputs": ["f(x)", "a", "h"], "outputs": ["forward", "backward", "central"], "solve": num_differences, "ex": ["sin(x)", "1", "0.1"]},
            F_RULES,
            {"name": "Lagrange Interpolation", "formula": "the one polynomial through all the points\nP(x) = Σ yᵢ · Π (x − xⱼ) / (xᵢ − xⱼ)",
             "inputs": ["data x", "data y", "x"], "outputs": ["P(x)"], "solve": num_lagrange, "ex": ["1, 2, 4", "1, 4, 16", "3"]},
            {"name": "Newton Divided Differences", "formula": "P(x) = c₀ + c₁(x − x₀) + c₂(x − x₀)(x − x₁) + …",
             "inputs": ["data x", "data y"], "outputs": ["c₀, c₁, …"], "solve": num_divided, "ex": ["1, 2, 4", "1, 4, 16"]},
            {"name": "Least Squares Polynomial", "formula": "the polynomial of a chosen degree that\nfits the points best",
             "inputs": ["data x", "data y", "degree"], "outputs": ["fit", "R²"], "solve": num_polyfit, "ex": ["0, 1, 2, 3, 4", "1, 3, 7, 13, 21", "2"]},
            F_NUMERIC_ODE,
            F_SOLVE_SYSTEM,
            {"name": "Jacobi and Gauss-Seidel", "formula": "solve A·x = b by repeating\nxᵢ = (bᵢ − Σ aᵢⱼ·xⱼ) / aᵢᵢ\nconverges when A is diagonally dominant",
             "inputs": [("A", "matrix"), ("b", "matrix"), "rounds"], "outputs": ["Jacobi", "Gauss-Seidel"], "solve": num_iterate, "ex": ["4,1; 2,5", "9; 12", "25"]},
            F_NORMS,
            {"name": "Taylor Polynomial", "formula": "f(a) + f′(a)(x − a) + f″(a)/2!·(x − a)² + …",
             "inputs": [("f(x)", "sym"), ("a", "sym"), "degree"], "outputs": ["polynomial"],
             "solve": lambda f, a, degree: sym_show(c2_taylor(f, a, degree)), "ex": ["e^x", "0", "4"], "graph": graph_taylor},
            {"name": "Error Formulas", "formula": "Taylor remainder:\n  |Rₙ| ≤ M·|x − a|ⁿ⁺¹ / (n + 1)!\ntrapezoid:  |E| ≤ (b − a)³·max|f″| / (12n²)\nmidpoint:   |E| ≤ (b − a)³·max|f″| / (24n²)\nSimpson:    |E| ≤ (b − a)⁵·max|f⁗| / (180n⁴)\nEuler: global error O(h)\nRK4:   global error O(h⁴)",
             "inputs": []},
            {"name": "Convergence and Floating Point", "formula": "bisection: linear, halves the error\nNewton: quadratic near a simple root\nsecant: order about 1.618\n\ndouble precision keeps about 16 digits\nmachine epsilon ≈ 2.2·10⁻¹⁶\nsubtracting nearly equal numbers\n   loses digits (cancellation)\ncondition number: how much A·x = b\n   magnifies input errors",
             "inputs": []},
        ],
    },
    "Complex Variables": {
        "angle": "RAD",
        "keys": [
            [("i", "i"), ("z", "z"), ("π", "π"), ("e", "e"), (",", ",")],
            [("eˣ", "e^("), ("ln", "ln("), ("√", "√("), ("x²", "^2"), ("xⁿ", "^")],
            [("sin", "sin("), ("cos", "cos("), ("|z|", "abs("), ("x", "x"), ("y", "y")],
        ],
        "formulas": [
            {"name": "Polar Form", "formula": "z = a + bi = r·(cos θ + i·sin θ) = r·e^(iθ)\nr = |z| = √(a² + b²)     θ = arg z",
             "inputs": [("z", "complex")], "outputs": ["z", "|z|", "arg z", "conjugate"], "solve": cx_forms, "ex": ["3 + 4i"]},
            {"name": "Arithmetic", "formula": "(a + bi)(c + di) = (ac − bd) + (ad + bc)i\nz / w = z·w̄ / |w|²",
             "inputs": [("z", "complex"), ("w", "complex")], "outputs": ["z + w", "z − w", "z · w", "z / w"], "solve": cx_arithmetic, "ex": ["3 + 4i", "1 - 2i"]},
            {"name": "Power (De Moivre)", "formula": "zⁿ = rⁿ·(cos nθ + i·sin nθ)",
             "inputs": [("z", "complex"), "n"], "outputs": ["zⁿ"], "solve": cx_power, "ex": ["1 + i", "8"]},
            {"name": "n-th Roots", "formula": "n roots, evenly spaced on a circle\nr^(1/n) · e^(i(θ + 2πk)/n),  k = 0 … n − 1",
             "inputs": [("z", "complex"), "n"], "outputs": ["roots"], "solve": cx_roots, "ex": ["8", "3"]},
            {"name": "Functions of z", "formula": "e^z = eˣ·(cos y + i·sin y)\nln z = ln|z| + i·arg z   (principal value)",
             "inputs": [("z", "complex")], "outputs": ["e^z", "ln z", "√z", "sin z", "cos z"], "solve": cx_functions, "ex": ["1 + i"]},
            {"name": "Quadratic with Complex Numbers", "formula": "a·z² + b·z + c = 0\nz = (−b ± √(b² − 4ac)) / 2a",
             "inputs": [("a", "complex"), ("b", "complex"), ("c", "complex")], "outputs": ["z₁", "z₂"], "solve": cx_quadratic, "ex": ["1", "2", "5"]},
            {"name": "Möbius Transformation", "formula": "w = (a·z + b) / (c·z + d)",
             "inputs": [("a", "complex"), ("b", "complex"), ("c", "complex"), ("d", "complex"), ("z", "complex")], "outputs": ["w"],
             "solve": cx_mobius, "ex": ["1", "-i", "1", "i", "1"]},
            {"name": "Cauchy-Riemann Check", "formula": "f = u(x, y) + i·v(x, y) is analytic when\nu_x = v_y   and   u_y = −v_x",
             "inputs": [("u(x,y)", "sym"), ("v(x,y)", "sym")], "outputs": ["u_x", "v_y", "u_y", "v_x", "verdict"], "solve": cx_cauchy_riemann, "ex": ["x^2 - y^2", "2*x*y"]},
            {"name": "Harmonic Conjugate", "formula": "u is harmonic when u_xx + u_yy = 0\nits conjugate v makes u + i·v analytic",
             "inputs": [("u(x,y)", "sym")], "outputs": ["u_xx + u_yy", "verdict", "v"], "solve": cx_harmonic, "ex": ["x^2 - y^2"]},
            {"name": "Residue", "formula": "the coefficient of 1/(z − z₀) in the Laurent series\nsimple pole: lim (z − z₀)·f(z)",
             "inputs": [("f(z)", "symc"), ("z₀", "symc")], "outputs": ["residue"], "solve": cx_residue, "ex": ["1/(z^2 + 1)", "i"]},
            {"name": "Series Around a Point", "formula": "Taylor or Laurent series of f(z) at z₀\nevery term below the power n",
             "inputs": [("f(z)", "symc"), ("z₀", "symc"), "n"], "outputs": ["series"], "solve": cx_series, "ex": ["e^z/z^2", "0", "4"]},
            {"name": "Euler's Formula", "formula": "e^(iθ) = cos θ + i·sin θ\ne^(iπ) + 1 = 0\ncos θ = (e^(iθ) + e^(−iθ)) / 2\nsin θ = (e^(iθ) − e^(−iθ)) / 2i\n|z·w| = |z|·|w|\narg(z·w) = arg z + arg w",
             "inputs": []},
            {"name": "Cauchy's Theorems", "formula": "f analytic inside and on a closed curve C:\n  ∮ f(z) dz = 0\nintegral formula:\n  f(a) = 1/(2πi) · ∮ f(z)/(z − a) dz\nderivatives:\n  f⁽ⁿ⁾(a) = n!/(2πi) · ∮ f(z)/(z − a)ⁿ⁺¹ dz\nLiouville: bounded and entire means constant",
             "inputs": []},
            {"name": "Residue Theorem", "formula": "∮ f(z) dz = 2πi · Σ residues inside C\n\npole of order m at z₀:\nRes = 1/(m − 1)! · lim dᵐ⁻¹/dzᵐ⁻¹\n         of (z − z₀)ᵐ·f(z)\n\nf = p/q with a simple zero of q:\nRes = p(z₀) / q′(z₀)",
             "inputs": []},
        ],
    },
    "Analysis & Topology": {
        #these courses are about proofs, so this class is a set of reference cards
        "angle": "RAD",
        "keys": KEYS_CALCULUS,
        "formulas": [
            {"name": "Real Numbers", "formula": "sup S: the least upper bound of S\ninf S: the greatest lower bound of S\ncompleteness: every nonempty set that is\n   bounded above has a sup\nArchimedean: for any x there is n > x\nthe rationals are dense: one sits\n   between any two reals\ntriangle inequality: |a + b| ≤ |a| + |b|",
             "inputs": []},
            {"name": "Sequences", "formula": "aₙ → L: for every ε > 0 there is N with\n   |aₙ − L| < ε for all n ≥ N\nmonotone and bounded: converges\nBolzano-Weierstrass: a bounded sequence\n   has a convergent subsequence\nCauchy: |aₙ − aₘ| < ε for n, m ≥ N\nin ℝ, Cauchy is the same as convergent\nsqueeze: aₙ ≤ bₙ ≤ cₙ, aₙ and cₙ → L",
             "inputs": []},
            {"name": "Limits and Continuity", "formula": "lim f(x) = L as x → a: for every ε > 0\n   there is δ > 0 with |f(x) − L| < ε\n   whenever 0 < |x − a| < δ\ncontinuous at a: lim f(x) = f(a)\nuniformly continuous: one δ works\n   for every point at once\ncontinuous on [a, b]: bounded, reaches\n   its max and min, uniformly continuous",
             "inputs": []},
            {"name": "Differentiation Theorems", "formula": "differentiable implies continuous\nRolle: f(a) = f(b) gives f′(c) = 0\nmean value: f′(c) = (f(b) − f(a))/(b − a)\nTaylor: f(x) = Pₙ(x) + Rₙ(x) with\n   Rₙ = f⁽ⁿ⁺¹⁾(c)·(x − a)ⁿ⁺¹ / (n + 1)!\nf′ > 0 on an interval: f is increasing",
             "inputs": []},
            {"name": "Riemann Integral", "formula": "lower sum L(f, P) ≤ upper sum U(f, P)\nintegrable: sup L = inf U\n   same as: for every ε there is P\n   with U(f, P) − L(f, P) < ε\ncontinuous on [a, b]: integrable\nmonotone on [a, b]: integrable\n|∫ f| ≤ ∫ |f|",
             "inputs": []},
            {"name": "Series", "formula": "Σ aₙ converges when its partial sums do\nabsolutely convergent: Σ |aₙ| converges,\n   and then Σ aₙ does too\nconditionally: converges, not absolutely\n   (then rearranging can change the sum)\nCauchy criterion: |aₘ + … + aₙ| < ε",
             "inputs": []},
            {"name": "Sequences of Functions", "formula": "pointwise: fₙ(x) → f(x) for each x\nuniform: sup |fₙ(x) − f(x)| → 0\nuniform limit of continuous functions\n   is continuous\nuniform convergence lets you swap\n   the limit and the integral\nWeierstrass M-test: |fₙ| ≤ Mₙ and\n   Σ Mₙ converges gives uniform convergence",
             "inputs": []},
            {"name": "Metric Spaces", "formula": "a distance d with:\n  d(x, y) ≥ 0, and 0 only when x = y\n  d(x, y) = d(y, x)\n  d(x, z) ≤ d(x, y) + d(y, z)\nopen ball: B(x, r) = {y : d(x, y) < r}\ncomplete: every Cauchy sequence converges\ncontraction mapping: d(Tx, Ty) ≤ c·d(x, y)\n   with c < 1 has one fixed point",
             "inputs": []},
            {"name": "Open and Closed Sets", "formula": "open: every point has a ball inside the set\nclosed: the complement is open,\n   same as holding all its limit points\nany union of open sets is open\na finite intersection of open sets is open\ninterior: the largest open set inside\nclosure: the smallest closed set around\nboundary: closure minus interior",
             "inputs": []},
            {"name": "Compact and Connected", "formula": "compact: every open cover has a\n   finite subcover\nHeine-Borel: in ℝⁿ, compact is the same\n   as closed and bounded\ncontinuous image of a compact set\n   is compact (so max and min exist)\nconnected: not a union of two disjoint\n   nonempty open sets\ncontinuous image of a connected set\n   is connected (intermediate value)",
             "inputs": []},
            {"name": "Topological Spaces", "formula": "a topology is a family of open sets:\n  ∅ and X are open\n  any union of open sets is open\n  finite intersections are open\ncontinuous: preimages of open sets are open\nhomeomorphism: continuous bijection\n   with a continuous inverse\nHausdorff: two points have disjoint\n   open neighborhoods\nbasis: every open set is a union from it",
             "inputs": []},
            {"name": "Cardinality", "formula": "countable: can be listed, like ℕ, ℤ, ℚ\nuncountable: ℝ, by Cantor's diagonal\n|A| < |power set of A|   always\na countable union of countable sets\n   is countable",
             "inputs": []},
        ],
    },
    "Graphing": {
        #the formulas here have no Compute button, they only draw
        "angle": "RAD",
        "keys": [
            [("x", "x"), ("y", "y"), ("t", "t"), ("n", "n"), (";", ";")],
            [("sin", "sin("), ("cos", "cos("), ("tan", "tan("), ("ln", "ln("), ("eˣ", "e^(")],
            [("x²", "^2"), ("xⁿ", "^"), ("√", "√("), ("π", "π"), ("|x|", "abs(")],
        ],
        "formulas": [
            {"name": "Graph Functions", "formula": "y = f(x)\ntype up to six functions with ; between them",
             "inputs": [("functions", "fns:x"), "x from", "x to"], "graph": graph_functions, "ex": ["sin(x); x^2/4", "-2*π", "2*π"]},
            {"name": "Parametric Curve", "formula": "x = x(t),  y = y(t)",
             "inputs": [("x(t)", "fn:t"), ("y(t)", "fn:t"), "t from", "t to"], "graph": graph_parametric, "ex": ["cos(3*t)", "sin(2*t)", "0", "2*π"]},
            {"name": "Polar Curve", "formula": "r = r(θ)   type θ as t\nthe angle follows the DEG / RAD switch",
             "inputs": [("r(t)", "fn:t"), "t from", "t to"], "graph": graph_polar, "ex": ["1 + cos(t)", "0", "2*π"]},
            {"name": "Implicit Curve", "formula": "every point where F(x, y) = 0\nlike a circle: x^2 + y^2 - 9",
             "inputs": [("F(x,y)", "fn:x,y"), "x from", "x to", "y from", "y to"], "graph": graph_implicit, "ex": ["x^2 + y^2 - 9", "-4", "4", "-4", "4"]},
            {"name": "3D Surface", "formula": "z = f(x, y)\ndrag the picture to turn it",
             "inputs": [("f(x,y)", "fn:x,y"), "x from", "x to", "y from", "y to"], "graph": graph_surface, "ex": ["sin(x)*cos(y)", "-3", "3", "-3", "3"]},
            {"name": "Contour Map", "formula": "level curves f(x, y) = c",
             "inputs": [("f(x,y)", "fn:x,y"), "x from", "x to", "y from", "y to"], "graph": graph_contour, "ex": ["x^2 - y^2", "-3", "3", "-3", "3"]},
            {"name": "Slope Field", "formula": "y′ = f(x, y)\nwith the solution through (x₀, y₀)",
             "inputs": [("f(x,y)", "fn:x,y"), "x from", "x to", "y from", "y to", "x₀", "y₀"], "graph": graph_slope_field,
             "ex": ["x - y", "-3", "3", "-3", "3", "0", "1"]},
            {"name": "Vector Field", "formula": "F(x, y) = (P, Q)",
             "inputs": [("P(x,y)", "fn:x,y"), ("Q(x,y)", "fn:x,y"), "x from", "x to", "y from", "y to"], "graph": graph_vector_field,
             "ex": ["-y", "x", "-3", "3", "-3", "3"]},
            {"name": "Sequence", "formula": "the terms a(n) plotted against n",
             "inputs": [("a(n)", "fn:n"), "n from", "n to"], "graph": graph_sequence, "ex": ["(1 + 1/n)^n", "1", "40"]},
            {"name": "Scatter Plot", "formula": "points with the least squares line",
             "inputs": ["data x", "data y"], "graph": graph_scatter, "ex": ["1, 2, 3, 4, 5", "2, 4, 5, 4, 5"]},
            {"name": "Histogram", "formula": "how often the data lands in each bin",
             "inputs": ["data", "bins"], "graph": graph_histogram, "ex": ["2, 4, 4, 5, 7, 9, 9, 10, 12", "5"]},
            {"name": "Box Plot", "formula": "min, Q₁, median, Q₃, max",
             "inputs": ["data"], "graph": graph_box, "ex": ["2, 4, 4, 5, 7, 9, 9, 10, 12"]},
            {"name": "Normal Curve", "formula": "shades P(a < X < b)",
             "inputs": ["a", "b", "μ", "σ"], "graph": graph_normal, "ex": ["-1", "1", "0", "1"]},
        ],
    },
}

#the number pad is the same for every class
COMMON_KEYS = [
    [("7", "7"), ("8", "8"), ("9", "9"), ("DEL", None), ("AC", None)],
    [("4", "4"), ("5", "5"), ("6", "6"), ("*", "*"), ("/", "/")],
    [("1", "1"), ("2", "2"), ("3", "3"), ("+", "+"), ("-", "-")],
    [("0", "0"), (".", "."), ("(", "("), (")", ")"), ("=", None)],
]
#######END OF CLASS TABLES#######

###READING WHAT WAS TYPED IN A FORMULA BOX###
#an input is either a plain label or a (label, kind) pair, this splits it into both
def input_parts(entry):
    if isinstance(entry, tuple):
        return entry
    return (entry, None)

#turn what was typed in a formula box into what the formula needs
def read_field(name, kind, text):
    if text == "":
        raise ValueError("fill in every box")
    if kind is None:
        #a function box hands back a function of x
        if name == "f(x)":
            return lambda value: work_out(text, {"x": value})
        #a data box hands back a list of numbers
        if name.startswith("data"):
            return [work_out(part) for part in text.split(",")]
        #every other box is one number, it can be typed as an expression like 1/3 or √2
        return work_out(text)
    #an exact expression, kept as a formula
    if kind == "sym":
        return to_sym(text)
    #an exact expression where i is the imaginary unit
    if kind == "symc":
        return to_sym(text, keep_i=True)
    #several exact expressions with ; between them
    if kind == "syms":
        return [to_sym(part.strip()) for part in text.split(";") if part.strip()]
    if kind == "matrix":
        return to_matrix(text)
    if kind == "complex":
        return work_out_complex(text)
    #several lists of numbers with ; between them
    if kind == "groups":
        return [[work_out(part) for part in group.split(",")] for group in text.split(";") if group.strip()]
    if kind == "text":
        return text
    #fn:x,y is a function of the letters after the colon
    letters = kind.split(":")[1].split(",")
    def make_function(source):
        return lambda *values: work_out(source, dict(zip(letters, values)))
    #fns is several of those with ; between them, each one keeps its text for the legend
    if kind.startswith("fns"):
        return [(part.strip(), make_function(part.strip())) for part in text.split(";") if part.strip()]
    return make_function(text)

#turn one answer into text, whatever kind of answer it is
def show_result(value):
    if isinstance(value, (str, int, float)):
        return show_number(value)
    if isinstance(value, complex):
        return show_complex(value)
    if isinstance(value, (list, tuple)):
        return show_list(value)
    #anything else is an exact sympy answer
    return sym_show(value)

#what to tell the user when a formula could not be worked out
def error_text(error):
    #a missing library and a problem the formula explains itself are shown as they are
    if isinstance(error, NeedsLibrary):
        return str(error)
    if isinstance(error, ZeroDivisionError):
        return "Error: division by zero"
    #sympy says so when it can't find an exact answer
    if isinstance(error, NotImplementedError):
        return "Error: no exact answer found for this one"
    if type(error).__name__ == "NonSquareMatrixError":
        return "Error: the matrix has to be square"
    if type(error).__name__ == "ShapeError":
        return "Error: the matrix sizes don't fit together"
    if isinstance(error, ValueError) and str(error) and len(str(error)) < 90:
        return "Error: " + str(error)
    return "Error: check your inputs"

#######END OF INPUT READING#######

#Let's make our GUI go dark
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

#create main GUI window
app = ctk.CTk()
#set title of window
app.title("The Ultimate College Calculator")
app.geometry("1320x860") #window size; main window

#find a file that sits next to the program, also when it runs as a .exe
def resource_path(name):
    folder = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(folder, name)

#put our icon on a window when the icon file is there
def set_icon(window):
    try:
        if os.path.exists(resource_path("ultimate_calc.ico")):
            window.iconbitmap(resource_path("ultimate_calc.ico"))
    except Exception:
        pass

set_icon(app)
#customtkinter puts its own icon on a new window after a moment, so ours is set once more after that
app.after(300, lambda: set_icon(app))

###SIDEBAR WITH ONE TAB FOR EACH CLASS###
sidebar = ctk.CTkFrame(app, width=230, corner_radius=0)
sidebar.pack(side="left", fill="y")
#make it so the sidebar doesn't expand when the window is resized
sidebar.pack_propagate(False)

#put the name on top of the sidebar
title_label = ctk.CTkLabel(sidebar, text="Ultimate\nCalculator", font=("Arial", 20, "bold"))
title_label.pack(padx=20, pady=(24, 14))

#switch between degrees and radians for the trig keys, kept at the bottom so it is always in view
angle_switch = ctk.CTkSegmentedButton(sidebar, values=["DEG", "RAD"])
angle_switch.set("DEG")
angle_switch.pack(side="bottom", padx=20, pady=(6, 20), fill="x")
angle_label = ctk.CTkLabel(sidebar, text="Angle Mode")
angle_label.pack(side="bottom", padx=20, pady=(10, 0), anchor="w")

#there are too many classes to fit on a small screen, so the list scrolls
class_list = ctk.CTkScrollableFrame(sidebar, fg_color="transparent")
class_list.pack(padx=4, pady=0, fill="both", expand=True)

#one button per class, kept in a dictionary so the selected one can be highlighted
class_buttons = {}
for class_name in CLASSES:
    #class_name=class_name freezes this button's own class, without it every button would open the last class
    button = ctk.CTkButton(class_list, text=class_name, height=34, font=("Arial", 14, "bold"), anchor="w",
                           fg_color="transparent", command=lambda class_name=class_name: show_class(class_name))
    button.pack(padx=6, pady=2, fill="x")
    class_buttons[class_name] = button

###FORMULA PANEL ON THE RIGHT###
formula_panel = ctk.CTkFrame(app, width=470, corner_radius=0)
formula_panel.pack(side="right", fill="y")
#keep the panel wide
formula_panel.pack_propagate(False)

formula_title = ctk.CTkLabel(formula_panel, text="Formulas", font=("Arial", 20, "bold"))
formula_title.pack(padx=15, pady=(24, 10))

#scrolling list of formula buttons for the selected class
formula_list = ctk.CTkScrollableFrame(formula_panel, height=230)
formula_list.pack(padx=15, pady=5, fill="x")

#the selected formula with its input boxes shows up here
formula_form = ctk.CTkScrollableFrame(formula_panel)
formula_form.pack(padx=15, pady=(5, 15), fill="both", expand=True)

###CALCULATOR IN THE MIDDLE###
calc_panel = ctk.CTkFrame(app, fg_color="transparent")
calc_panel.pack(side="left", fill="both", expand=True)

#shows which class is selected
calc_title = ctk.CTkLabel(calc_panel, text="", font=("Arial", 20, "bold"))
calc_title.pack(padx=15, pady=(24, 10))

#the display, the user can also click in it and type
calc_display = ctk.CTkEntry(calc_panel, font=("Consolas", 22), height=50, justify="right")
calc_display.pack(padx=15, pady=5, fill="x")

#frame that holds the grid of keys
calc_keys = ctk.CTkFrame(calc_panel, fg_color="transparent")
calc_keys.pack(padx=15, pady=10)

#running history of every calculation that was done
calc_tape = ctk.CTkTextbox(calc_panel, font=("Consolas", 13), text_color="gray", wrap="word", corner_radius=12)
calc_tape.pack(padx=15, pady=(5, 15), fill="both", expand=True)

#add one line to the end of the history and scroll down to it
def add_tape(text):
    calc_tape.insert("end", text + "\n")
    calc_tape.see("end")

#the keys type into whichever box was clicked last, the display or a formula box
typing_target = calc_display

def set_target(box):
    global typing_target
    typing_target = box

#add a key's text to the end of the selected box
def calc_press(key):
    typing_target.insert("end", key)

#clear the selected box
def calc_clear():
    typing_target.delete(0, "end")

#delete the last character in the selected box
def calc_delete():
    shown = typing_target.get()
    typing_target.delete(0, "end")
    typing_target.insert(0, shown[:-1])

#work out the answer when = is pressed
def calc_equal(event=None):
    #what the user entered
    shown = calc_display.get().strip()
    #nothing to do if the display is empty
    if shown == "":
        return
    calc_display.delete(0, "end")
    try:
        #round off tiny floating point errors and drop trailing zeros
        answer = show_number(work_out(shown), 10)
        #show the full calculation in the history and the answer on the display
        add_tape(f"{shown} = {answer}")
        calc_display.insert(0, answer)
    except Exception:
        #anything that can't be worked out shows as an error
        add_tape(f"{shown} = Error")

#build the grid of keys for a class, its own rows first and then the number pad
def build_keys(class_rows):
    #remove the keys of the class that was showing before
    for old_key in calc_keys.winfo_children():
        old_key.destroy()
    for row_number, row in enumerate(class_rows + COMMON_KEYS):
        for column_number, (label, typed) in enumerate(row):
            #the three special keys call their own function, every other key types its text
            if label == "DEL":
                action = calc_delete
            elif label == "AC":
                action = calc_clear
            elif label == "=":
                action = calc_equal
            else:
                #typed=typed freezes this key's own text, without it every key would type the last one in the table
                action = lambda typed=typed: calc_press(typed)
            #create the key
            key = ctk.CTkButton(calc_keys, text=label, width=74, height=46, font=("Arial", 16, "bold"), command=action)
            #the class rows are green so they stand out, number keys are gray, the rest keep the theme color
            if row_number < len(class_rows):
                key.configure(fg_color="#2FA572", hover_color="#268A5E")
            elif label.isdigit() or label == ".":
                key.configure(fg_color="#4A4D50", hover_color="#5A5D60")
            #place the key in the grid
            key.grid(row=row_number, column=column_number, padx=2, pady=2)

###THE GRAPH WINDOW###
#matplotlib is only loaded when the first graph is drawn, so the calculator still opens fast
graph_parts = None
graph_window = None
graph_figure = None
graph_canvas = None

def need_matplotlib():
    global graph_parts
    if graph_parts is None:
        try:
            import matplotlib
            matplotlib.use("TkAgg")
            from matplotlib.figure import Figure
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
        except ImportError:
            raise NeedsLibrary("Graphs need matplotlib.\nInstall it with: pip install matplotlib")
        graph_parts = (Figure, FigureCanvasTkAgg, NavigationToolbar2Tk)
    return graph_parts

#open the graph window, or hand back the one that is already open
def open_graph_window():
    global graph_window, graph_figure, graph_canvas
    Figure, FigureCanvasTkAgg, NavigationToolbar2Tk = need_matplotlib()
    if graph_window is None or not graph_window.winfo_exists():
        graph_window = ctk.CTkToplevel(app)
        graph_window.geometry("820x680")
        graph_window.after(300, lambda: set_icon(graph_window))
        graph_figure = Figure(figsize=(8, 6), dpi=100, facecolor="#1d1e1e")
        graph_canvas = FigureCanvasTkAgg(graph_figure, master=graph_window)
        #the toolbar under the graph lets the user zoom, drag and save the picture
        toolbar = NavigationToolbar2Tk(graph_canvas, graph_window, pack_toolbar=False)
        toolbar.update()
        toolbar.pack(side="bottom", fill="x")
        graph_canvas.get_tk_widget().pack(side="top", fill="both", expand=True)
    #bring the window to the front, new windows like to hide behind the main one
    graph_window.deiconify()
    graph_window.after(150, graph_window.lift)
    return graph_figure

#draw the graph of the selected formula from what is in its boxes
def draw_formula(formula, boxes, result_box):
    try:
        values = [read_field(name, kind, box.get().strip()) for name, kind, box in boxes]
        fig = open_graph_window()
        fig.clear()
        formula["graph"](fig, *values)
        graph_canvas.draw()
        graph_window.title(formula["name"])
        if "solve" not in formula:
            show_answer(result_box, "", "#2FA572")
    except Exception as error:
        show_answer(result_box, error_text(error), "#D9534F")

###THE FORMULA FORM###
#put text in the answer box under a formula and make the box tall enough for it
def show_answer(result_box, text, color):
    result_box.configure(state="normal")
    result_box.delete("1.0", "end")
    result_box.insert("1.0", text)
    lines = text.count("\n") + 1 + sum(len(line) // 46 for line in text.split("\n"))
    #a matrix has to keep its columns lined up, so its lines are never wrapped
    result_box.configure(text_color=color, height=min(max(lines, 1), 16) * 21 + 16, wrap="none" if "[ " in text else "word",
                         state="disabled")
    if text:
        result_box.pack(padx=10, pady=5, fill="x")
    else:
        result_box.pack_forget()

#work out the selected formula from what is in its boxes
def compute_formula(formula, boxes, result_box):
    try:
        values = [read_field(name, kind, box.get().strip()) for name, kind, box in boxes]
        results = formula["solve"](*values)
        #a formula with one answer gives a single value, put it in a tuple so both cases work the same
        if not isinstance(results, tuple):
            results = (results,)
        lines = []
        for label, value in zip(formula["outputs"], results):
            shown = show_result(value)
            #an answer with several lines starts on its own line under its label
            lines.append(f"{label} =\n{shown}" if "\n" in shown else f"{label} = {shown}")
        show_answer(result_box, "\n".join(lines), "#2FA572")
        add_tape(f"{formula['name']}:  " + ",  ".join(line.replace("\n", " ") for line in lines))
        #put the first answer on the display so the user can keep working with it
        if isinstance(results[0], (int, float)) and not isinstance(results[0], bool):
            calc_display.delete(0, "end")
            calc_display.insert(0, show_number(results[0], 10))
    except Exception as error:
        show_answer(result_box, error_text(error), "#D9534F")

#empty the formula form and show a hint in it
def clear_form(hint):
    for old_widget in formula_form.winfo_children():
        old_widget.destroy()
    #the box the keys were typing into may be gone now, so go back to the display
    set_target(calc_display)
    if hint:
        ctk.CTkLabel(formula_form, text=hint, text_color="gray").pack(padx=10, pady=20)

#show a formula with one labeled box for each of its inputs
def show_formula(formula):
    clear_form("")
    ctk.CTkLabel(formula_form, text=formula["name"], font=("Arial", 17, "bold"), wraplength=400).pack(padx=10, pady=(10, 5))
    ctk.CTkLabel(formula_form, text=formula["formula"], font=("Consolas", 14), wraplength=410, justify="left").pack(padx=10, pady=(0, 10))
    #a reference card has no inputs so there is nothing else to build
    if not formula["inputs"]:
        return
    result_box = ctk.CTkTextbox(formula_form, font=("Consolas", 15), height=40, fg_color="#1d1e1e", corner_radius=8)
    boxes = []
    compute = lambda event=None: compute_formula(formula, boxes, result_box)
    draw = lambda event=None: draw_formula(formula, boxes, result_box)
    names = [input_parts(entry)[0] for entry in formula["inputs"]]
    #short names sit left of their box, long ones go above it
    beside = max(len(name) for name in names) <= 8
    for number, entry in enumerate(formula["inputs"]):
        name, kind = input_parts(entry)
        row = ctk.CTkFrame(formula_form, fg_color="transparent")
        row.pack(padx=10, pady=3, fill="x")
        if beside:
            ctk.CTkLabel(row, text=name, width=84, anchor="e", font=("Arial", 15, "bold")).pack(side="left", padx=(0, 8))
        else:
            ctk.CTkLabel(row, text=name, anchor="w", font=("Arial", 14, "bold")).pack(anchor="w")
        #the gray hint in the box shows an example of what to type
        box = ctk.CTkEntry(row, placeholder_text="like " + formula["ex"][number], font=("Consolas", 15), height=34)
        if beside:
            box.pack(side="left", fill="x", expand=True)
        else:
            box.pack(fill="x")
        #clicking in a box makes the calculator keys type into it
        box.bind("<FocusIn>", lambda event, box=box: set_target(box))
        #pressing enter in any box works the same as the compute button, or the graph button when there is no compute
        box.bind("<Return>", compute if "solve" in formula else draw)
        boxes.append((name, kind, box))
    buttons = ctk.CTkFrame(formula_form, fg_color="transparent")
    buttons.pack(padx=10, pady=10, fill="x")
    if "solve" in formula:
        ctk.CTkButton(buttons, text="Compute", height=38, font=("Arial", 15, "bold"), command=compute).pack(side="left", fill="x", expand=True)
    if "graph" in formula:
        ctk.CTkButton(buttons, text="Graph", height=38, font=("Arial", 15, "bold"), fg_color="#2FA572", hover_color="#268A5E",
                      command=draw).pack(side="left", fill="x", expand=True, padx=(6 if "solve" in formula else 0, 0))
    #put the cursor in the first box so the user can start typing right away
    boxes[0][2].focus()

#switch the whole calculator over to a class
def show_class(class_name):
    chosen = CLASSES[class_name]
    calc_title.configure(text=f"{class_name} Calculator")
    #highlight the selected class in the sidebar
    for name, button in class_buttons.items():
        button.configure(fg_color="#1F6AA5" if name == class_name else "transparent")
    #each class starts in the angle mode it normally uses
    angle_switch.set(chosen["angle"])
    build_keys(chosen["keys"])
    #swap the formula buttons for the ones of this class
    for old_button in formula_list.winfo_children():
        old_button.destroy()
    for formula in chosen["formulas"]:
        #formula=formula freezes this button's own formula
        ctk.CTkButton(formula_list, text=formula["name"], height=32, anchor="w", fg_color="#4A4D50", hover_color="#5A5D60",
                      command=lambda formula=formula: show_formula(formula)).pack(padx=4, pady=2, fill="x")
    clear_form("Pick a formula above")

#clicking in the display makes the calculator keys type into it again
calc_display.bind("<FocusIn>", lambda event: set_target(calc_display))
#pressing enter while typing in the display works the same as the = key
calc_display.bind("<Return>", calc_equal)

#when the app starts show the first class
show_class("Algebra")
#start the GUI main loop and keep the window open until the user closes it
app.mainloop()