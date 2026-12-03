import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(page_title="Is an A Still an A?", page_icon=":mortar_board:", layout="wide")

# change this if your GitHub repo has a different name
REPO_URL = "https://github.com/AirlessEA/uiuc-grade-inflation"

df = pd.read_csv("uiuc-gpa-dataset.csv", encoding="latin-1")

df = df[(df["Term"] == "Fall") | (df["Term"] == "Spring")]

df["Grade Points"] = (df["A+"] * 4.0 + df["A"] * 4.0 + df["A-"] * 3.67 +
                      df["B+"] * 3.33 + df["B"] * 3.0 + df["B-"] * 2.67 +
                      df["C+"] * 2.33 + df["C"] * 2.0 + df["C-"] * 1.67 +
                      df["D+"] * 1.33 + df["D"] * 1.0 + df["D-"] * 0.67 +
                      df["F"] * 0.0)

df["A range"] = df["A+"] + df["A"] + df["A-"]
df["B range"] = df["B+"] + df["B"] + df["B-"]
df["C range"] = df["C+"] + df["C"] + df["C-"]
df["D or F"] = df["D+"] + df["D"] + df["D-"] + df["F"]

dept_names = {
    "CHEM": "Chemistry", "CS": "Computer Science", "MATH": "Mathematics",
    "BADM": "Business Administration", "ECON": "Economics", "PSYC": "Psychology",
    "PHYS": "Physics", "ACCY": "Accountancy", "ECE": "Electrical & Computer Eng.",
    "MCB": "Molecular & Cellular Biology", "CHLH": "Community Health", "STAT": "Statistics",
    "FIN": "Finance", "KIN": "Kinesiology", "RST": "Recreation, Sport & Tourism",
    "CMN": "Communication", "ACE": "Agricultural & Consumer Econ.", "ANTH": "Anthropology",
    "PS": "Political Science", "SHS": "Speech & Hearing Science", "ME": "Mechanical Eng.",
    "CEE": "Civil & Environmental Eng.", "FSHN": "Food Science & Nutrition",
    "IB": "Integrative Biology", "ANSC": "Animal Sciences", "LAW": "Law", "HIST": "History",
    "ADV": "Advertising", "ENGL": "English", "MUS": "Music", "MBA": "MBA Program",
    "TAM": "Theoretical & Applied Mechanics", "SOC": "Sociology", "ARCH": "Architecture",
    "CLCV": "Classical Civilization", "ASTR": "Astronomy", "ATMS": "Atmospheric Sciences",
    "AE": "Aerospace Eng.", "NRES": "Natural Resources & Env. Sci.", "PHIL": "Philosophy",
    "HDFS": "Human Dev. & Family Studies", "MSE": "Materials Science & Eng.",
    "THEA": "Theatre", "SOCW": "Social Work", "LAS": "Liberal Arts & Sciences",
    "IS": "Information Sciences", "SPED": "Special Education", "MACS": "Media & Cinema Studies",
    "EPSY": "Educational Psychology",
}
def dept_label(code):
    if code in dept_names:
        return dept_names[code] + " (" + code + ")"
    return code
campus = df.groupby("Year")[["Grade Points", "Students"]].sum().reset_index()
campus["GPA"] = (campus["Grade Points"]/campus["Students"]).round(2)
campus["Group"] = "All of UIUC"
category_colors = ["#4c78a8", "#f58518", "#e45756", "#72b7b2", "#54a24b",
                   "#eeca3b", "#b279a2", "#ff9da6", "#9d755d", "#bab0ac"]
def big_text(chart):
    return chart.configure_axis(
        labelFontSize=14, titleFontSize=16, labelLimit=320
    ).configure_legend(
        labelFontSize=14, titleFontSize=15, labelLimit=320
    ).configure_title(
        fontSize=20, anchor="start"
    )
def hover_line_chart(data, title, y_title):
    groups = ["All of UIUC"] + [g for g in data["Group"].unique() if g != "All of UIUC"]
    colors = ["black"] +category_colors[:len(groups) - 1]

    low = min(2.4, round(data["GPA"].min() - 0.15, 1))

    nearest = alt.selection_point(nearest=True, on="mouseover",
                                  fields=["Year"],empty=False)

    line = alt.Chart(data).mark_line(strokeWidth=3).encode(
        x=alt.X("Year:Q", axis=alt.Axis(format="d", title="Year"),
                scale=alt.Scale(domain=[data["Year"].min(), data["Year"].max()], nice=False)),
        y=alt.Y("GPA:Q", scale=alt.Scale(domain=[low, 4.0]), axis=alt.Axis(title=y_title)),
        color=alt.Color("Group:N", scale=alt.Scale(domain=groups, range=colors),
                        title="Line"),
    )
    selectors = alt.Chart(data).mark_point().encode(
        x="Year:Q",
        opacity=alt.value(0),
    ).add_params(
        nearest
    )
    points = line.mark_point(size=80, filled=True).encode(
        opacity=alt.condition(nearest, alt.value(1), alt.value(0)),
        tooltip=[alt.Tooltip("Group:N", title="Group"), alt.Tooltip("Year:Q", title="Year"),
                 alt.Tooltip("GPA:Q", title="Average GPA")],
    )
    text = line.mark_text(align="left", dx=7, dy=-8, fontSize=14, fontWeight="bold").encode(
        text=alt.condition(nearest, "GPA:Q", alt.value(" "))
    )
    rules = alt.Chart(data).mark_rule(color="gray").encode(
        x="Year:Q",
    ).transform_filter(
        nearest
    )
    chart = alt.layer(line, selectors, points, rules, text).properties(
        title=title, height=480
    )
    return big_text(chart)

st.title("Is an A Still an A? Twenty Years of Grades at the University of Illinois")
st.markdown("**By Eshaan Andotra** (individual project)")

st.markdown("""If you took a class at the University of Illinois in 2005, the average grade handed out was about a 3.17 on the 4.0 scale, which is somewhere between a B and a B+. In spring 2026 it was a 3.56. That's a lot closer to an A- than a B. So what changed? Did students get smarter, or did it just get easier to get an A? I'm a student here, so honestly I kind of wanted to know where my own grades fit in, and I ended up going through every grade the university has released from 2005 to 2026 to find out.""")

st.markdown("""All of this comes from the [UIUC GPA dataset](https://github.com/wadefagen/datasets/tree/main/gpa), a public dataset on GitHub put together by Wade Fagen-Ulmschneider. The university released the grades through Freedom of Information Act requests, and since spring 2025 through a proposal the Illinois Student Council brought to the campus Senate. Each row in the dataset is one class in one semester (for example CS 225 in Fall 2017) along with how many students got each letter grade. I only used the regular Fall and Spring semesters, which comes out to about 6.1 million grades across 187 departments. Classes with 20 or fewer students aren't in the data at all because the university leaves them out to protect student privacy. To get an average, I turned every letter grade into its point value (an A- is 3.67, a B+ is 3.33 and so on) and averaged all of them together, so a 500 person lecture counts more than a 30 person seminar.""")


#contextual chart 1: letter grades by year

st.header("Where did all the B's go?")

letters = df.groupby("Year")[["A range", "B range", "C range", "D or F", "Students"]].sum().reset_index()
for col in ["A range", "B range", "C range", "D or F"]:
    letters[col] = (letters[col] / letters["Students"] * 100).round(1)
letters = letters.rename(columns={"A range": "A", "B range": "B", "C range": "C"})
letters_long = letters.melt(id_vars=["Year"], value_vars=["A", "B", "C", "D or F"],
                            var_name="Letter grade", value_name="Percent of grades")
letters_long["Stack order"] = letters_long["Letter grade"].replace({"A": 1, "B": 2, "C": 3, "D or F": 4})

letter_chart = alt.Chart(letters_long).mark_bar().encode(
    x=alt.X("Year:O", axis=alt.Axis(title="Year", labelAngle=-45)),
    y=alt.Y("Percent of grades:Q", axis=alt.Axis(title="Percent of all letter grades"),
            scale=alt.Scale(domain=[0, 100])),
    color=alt.Color("Letter grade:O", scale=alt.Scale(scheme="viridis"), title="Letter grade"),
    order=alt.Order("Stack order:Q", sort="ascending"),
    tooltip=["Year:O", "Letter grade:O", alt.Tooltip("Percent of grades:Q", title="Percent")],
).properties(
    title="What share of grades were A's, B's, C's, and D's or F's?", height=450
)

st.altair_chart(big_text(letter_chart), width="stretch", theme=None)
st.caption("Each bar is one year of Fall and Spring grades (2026 only has spring so far). Hover over a bar to see the exact percentages. Letter grades have a built-in order, so I used a color scale that also goes in order, from dark for A's to light for D's and F's. I made this chart myself from the UIUC GPA dataset.")

st.markdown("""Look at the dark purple part of each bar. In 2005, 45% of all letter grades were some kind of A. By spring 2026 it was 72%, so almost 3 out of every 4 grades. That's a huge jump. The A+ by itself went from 5.5% of grades to 23.3%, which means almost 1 in 4 grades is now the highest grade you can get. Most of that space came out of the B's, which fell from 36% of grades to 19%. C's got cut in half too, going from 13.6% to 6.0%. Meanwhile D's and F's stayed around 5% until 2020 and have been lower most years since. So the bottom of the scale didn't move much. The big change is the share of B's shrinking while the share of A's kept growing.""")


#interactive chart: departments and courses

st.header("Find your department (or your class)")

st.markdown("""So is this happening everywhere, or just in some departments? This chart lets you check for yourself. The black line is the average for all of UIUC, and every other line is a department you picked. Use the menu to add or remove departments (up to 10 at a time) and drag the slider to zoom in on certain years. If you want to look up a specific class, click the **By course** tab and type something like CS 225 into the menu. Hover over the chart and a gray line shows up with the exact average GPA for every line in that year.""")
year_range = st.slider("Years to show:", 2005, 2026, (2005, 2026))
tab1, tab2 = st.tabs(["By department", "By course"])
with tab1:
    dept_sizes = df.groupby("Subject")["Students"].sum().sort_values(ascending=False)
    big_depts = dept_sizes.index[:50].tolist()
    dept_options = [dept_label(code) for code in big_depts]
    depts_selected = st.multiselect(
        "Pick up to 10 departments to compare with the campus average:",
        dept_options,
        default=[dept_label("MATH"), dept_label("CS"), dept_label("ECON"), dept_label("ENGL")],
        max_selections=10,
    )

    codes_selected = [code for code in big_depts if dept_label(code) in depts_selected]
    dept_df = df[df["Subject"].isin(codes_selected)]
    dept_year = dept_df.groupby(["Subject", "Year"])[["Grade Points", "Students"]].sum().reset_index()
    dept_year["GPA"] = (dept_year["Grade Points"] / dept_year["Students"]).round(2)
    dept_year["Group"] = dept_year["Subject"].replace(
        {code: dept_label(code) for code in codes_selected})

    plot_df = pd.concat([campus[["Group", "Year", "GPA"]], dept_year[["Group", "Year", "GPA"]]])
    plot_df = plot_df[(plot_df["Year"] >= year_range[0]) & (plot_df["Year"] <= year_range[1])]

    st.altair_chart(hover_line_chart(plot_df, "Average GPA by department, Fall and Spring semesters",
                                     "Average GPA (4.0 = A)"),
                    width="stretch", theme=None)

with tab2:
    course_sizes = df.groupby(["Subject", "Number"])["Students"].sum().reset_index()
    course_sizes = course_sizes[course_sizes["Students"] >= 200]
    titles = df.sort_values("Year").groupby(["Subject", "Number"])["Course Title"].last().reset_index()
    course_sizes = course_sizes.merge(titles, on=["Subject", "Number"])
    course_sizes["Label"] = (course_sizes["Subject"] + " " + course_sizes["Number"].astype(str)
                             + ": " + course_sizes["Course Title"])
    course_options = course_sizes["Label"].tolist()

    courses_selected = st.multiselect(
        "Type a course (like CS 225) and pick up to 10:",
        course_options,
        default=["CHEM 102: General Chemistry I", "MATH 221: Calculus I",
                 "ECON 102: Microeconomic Principles", "PSYC 100: Intro Psych"],
        max_selections=10,
    )

    chosen = course_sizes[course_sizes["Label"].isin(courses_selected)]
    course_df = df.merge(chosen[["Subject", "Number", "Label"]], on=["Subject", "Number"])
    course_year = course_df.groupby(["Label", "Year"])[["Grade Points", "Students"]].sum().reset_index()
    course_year["GPA"] = (course_year["Grade Points"] / course_year["Students"]).round(2)
    course_year["Group"] = course_year["Label"]

    plot_df2 = pd.concat([campus[["Group", "Year", "GPA"]], course_year[["Group", "Year", "GPA"]]])
    plot_df2 = plot_df2[(plot_df2["Year"] >= year_range[0]) & (plot_df2["Year"] <= year_range[1])]

    st.altair_chart(hover_line_chart(plot_df2, "Average GPA by course, Fall and Spring semesters",
                                     "Average GPA (4.0 = A)"),
                    width="stretch", theme=None)

st.caption("The average GPA here is the average of every letter grade given in that department or class during Fall and Spring semesters (2026 only has spring so far). A class needs at least 200 graded students across all years to show up in the course menu. Departments and classes don't have any order to them, so each line just gets its own color, and the campus average is always black so it's easy to find.")

st.markdown("""Out of the 4 departments that are already picked, only English was above the campus average in 2005. Math is still the lowest of the 4, but it went from 2.73 to 3.36. CS went from 3.02 to 3.61 and has been above the campus average every year since 2018. Switch to the course tab and it gets more interesting though. CHEM 102 and MATH 221 are 2 classes a lot of first years take, and even though they bounce around from year to year, they're pretty much where they were 20 years ago (CHEM 102 went from 2.43 in 2005 to 2.56 in 2026). Meanwhile ECON 102 went from 2.79 to 3.64 and PSYC 100 went from 2.80 to 3.69. So some of the hardest intro classes grade about the same now as they did in 2005, while others went up by almost a full letter grade. That's a big split.""")

st.markdown("""You might also notice that almost every line jumps in 2020. What happened there? Classes moved online on March 23, 2020 because of COVID, and the university changed its grading rules for that semester. Students could switch any or all of their Spring 2020 classes to credit/no credit, which doesn't count toward GPA, and the deadline to do that or drop a class got pushed back to May 6. This affects the data in a way that's easy to miss. A credit/no credit grade isn't a letter grade, so it never shows up here. Let's say a student thought they were headed for a C or a D in a class; they could switch it to credit/no credit and that grade disappeared from the dataset, so some of the 2020 jump comes from which grades got counted on top of any easier grading. You can see the same thing with withdrawals (the W on a transcript). From 2005 to 2019 about 0.44% of students ended a class with a W, but in Spring 2020 it was 0.08% and it stayed near zero until fall 2021. The average dipped back down to 3.42 in 2021, but by fall 2023 it was higher than the 2020 peak and it hasn't come down since.""")


# Contextual chart 2: departments then vs. now

st.header("Did every department go up?")

early = df[(df["Year"] >= 2005) & (df["Year"] <= 2009)]
late = df[(df["Year"] >= 2022) & (df["Year"] <= 2026)]
early_gpa = early.groupby("Subject")[["Grade Points", "Students"]].sum().reset_index()
late_gpa = late.groupby("Subject")[["Grade Points", "Students"]].sum().reset_index()
early_gpa["2005-2009"] = (early_gpa["Grade Points"] / early_gpa["Students"]).round(2)
late_gpa["2022-2026"] = (late_gpa["Grade Points"] / late_gpa["Students"]).round(2)

then_now = early_gpa[["Subject", "2005-2009"]].merge(late_gpa[["Subject", "2022-2026"]], on="Subject")
then_now = then_now[then_now["Subject"].isin(dept_sizes.index[:30].tolist())]
then_now = then_now.merge(dept_sizes.reset_index(), on="Subject").sort_values(
    "Students", ascending=False).head(25)
then_now["Department"] = then_now["Subject"].replace({code: dept_label(code) for code in then_now["Subject"]})
then_now["Change"] = (then_now["2022-2026"] - then_now["2005-2009"]).round(2)
then_now = then_now.sort_values("2005-2009")
dept_order = then_now["Department"].tolist()

then_now_long = then_now.melt(id_vars=["Department", "Change"], value_vars=["2005-2009", "2022-2026"],
                              var_name="Years", value_name="Average GPA")

rule = alt.Chart(then_now).mark_rule(color="gray", strokeWidth=2).encode(
    y=alt.Y("Department:N", sort=dept_order),
    x=alt.X("2005-2009:Q", scale=alt.Scale(domain=[2.5, 4.0])),
    x2="2022-2026:Q",
)

dots = alt.Chart(then_now_long).mark_circle(size=160, opacity=1).encode(
    y=alt.Y("Department:N", sort=dept_order, axis=alt.Axis(title=None)),
    x=alt.X("Average GPA:Q", scale=alt.Scale(domain=[2.5, 4.0]),
            axis=alt.Axis(title="Average GPA (4.0 = A)")),
    color=alt.Color("Years:N", scale=alt.Scale(domain=["2005-2009", "2022-2026"],
                                               range=["#a0a0a0", "#1f4e9c"]),
                    title="Years"),
    tooltip=["Department:N", "Years:N", "Average GPA:Q",
             alt.Tooltip("Change:Q", title="Change in GPA")],
)

then_now_chart = alt.layer(rule, dots).properties(
    title="The 25 biggest departments, then vs. now", height=750
)

st.altair_chart(big_text(then_now_chart), width="stretch", theme=None)
st.caption("Gray dots are each department's average GPA from 2005 to 2009 and blue dots are from 2022 to 2026 (2026 only has spring so far). The line connecting them shows how far the department moved. I used dots here because bars have to start at zero, and since every department sits somewhere between 2.7 and 3.8 the differences would be hard to see on bars. Gray is the past and blue is now so the newer number stands out. Departments are sorted by their 2005 to 2009 GPA with the lowest at the top. I made this chart myself from the UIUC GPA dataset.")

st.markdown("""Yes, all 25 of the biggest departments went up. How much they went up is really different though. Computer Science went up the most, from 3.07 to 3.58, and Economics was right behind it. On the other end, Kinesiology only went from 3.53 to 3.61 and Statistics went up by just 0.10. The order at the bottom hasn't changed much either. Out of these 25, Math was the hardest grading department back then (2.75) and it still is now (3.14), with Chemistry and Physics right above it. The gap between the lowest and highest department did shrink a little, from 0.78 to 0.62, which is honestly a smaller change than I expected given how much everything else moved.""")


#closing and sources

st.header("So is an A still an A?")

st.markdown("""I think it depends on who you ask. This data shows pretty clearly that grades at UIUC went up, but it can't tell us why. Students might be coming in better prepared, or it might just be easier to get an A than it used to be, and my guess is it's some of both. What I can say is that a 3.5 doesn't mean what it did in 2005. Back then the average grade was a 3.17, so a 3.5 was well above it. Now the average grade is a 3.56, so the same 3.5 is actually a little below. As a student that's kind of a weird thing to think about, especially when internships and grad schools still look at GPA like it means the same thing it always has. If you're curious about your own major, go back up to the interactive chart and look it up. There's a good chance it went up too.""")

st.header("About the data and sources")

st.markdown("""The main dataset is the [UIUC GPA dataset](https://github.com/wadefagen/datasets/tree/main/gpa)
by Wade Fagen-Ulmschneider, which was last updated on October 29, 2026. You can
[download the full CSV file here](https://raw.githubusercontent.com/wadefagen/datasets/main/gpa/uiuc-gpa-dataset.csv),
and the exact copy I used is saved in [my GitHub repo for this project](""" + REPO_URL + """). It covers every
class with 21 or more students from 2005 through summer 2026, and I only used the Fall and Spring semesters.""")

st.markdown("""To turn letter grades into GPA I used the usual 4.0 scale (A+ and A are 4.0, A- is 3.67, B+ is 3.33,
B is 3.0, B- is 2.67, C+ is 2.33, C is 2.0, C- is 1.67, D+ is 1.33, D is 1.0, D- is 0.67 and F is 0). W's
aren't part of GPA, so they're left out of every average.""")

st.markdown("""I made both contextual charts on this page (the letter grade bar chart and the department dot plot)
and the interactive chart myself from the UIUC GPA dataset. The code for every chart is in
[app.py on GitHub](""" + REPO_URL + """/blob/main/app.py).""")

st.subheader("Sources")

st.markdown("""
- Fagen-Ulmschneider, Wade. [University of Illinois' GPA Dataset](https://github.com/wadefagen/datasets/tree/main/gpa). GitHub, updated October 29, 2026.
- Cangellaris, Andreas. [Message to students on moving to online instruction](https://massmail.illinois.edu/massmail/8765263.html). University of Illinois Massmail, March 2020.
- Cangellaris, Andreas. [Extending Spring 2020 Academic Deadlines for Students](https://massmail.illinois.edu/massmail/5041845.html). University of Illinois Massmail, April 29, 2020.
- School of Chemical Sciences, University of Illinois. [Spring 2020 CR/NC and Deadline Information FAQ](https://scs.illinois.edu/spring-2020-crnc-and-deadline-information-faq).
- Andotra, Eshaan. [Code for this app and all of its charts](""" + REPO_URL + """/blob/main/app.py). GitHub, 2026.
""")
