
import { useState } from "react";
import "./App.css";

import {
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";

const API_BASE_URL = (
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

function App() {
  // FILE UPLOAD
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploadMessage, setUploadMessage] = useState("");
  const [uploadData, setUploadData] = useState(null);
  const [loading, setLoading] = useState(false);

  // DATA CLEANING
  const [removeDuplicates, setRemoveDuplicates] = useState(false);
  const [cleaningData, setCleaningData] = useState(null);
  const [cleaningMessage, setCleaningMessage] = useState("");
  const [cleaningLoading, setCleaningLoading] = useState(false);

  // EDA
  const [edaData, setEdaData] = useState(null);
  const [edaMessage, setEdaMessage] = useState("");
  const [edaLoading, setEdaLoading] = useState(false);

  // DASHBOARD FILTERS
  const [selectedCity, setSelectedCity] = useState("All");
  const [availableCities, setAvailableCities] = useState([]);
  const [selectedYear, setSelectedYear] = useState("All");
  const [availableYears, setAvailableYears] = useState([]);

  // AI ASSISTANT
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [assistantLoading, setAssistantLoading] = useState(false);

  // ADVANCED INSIGHTS
  const [insightsData, setInsightsData] = useState(null);
  const [insightsLoading, setInsightsLoading] = useState(false);
  const [insightsMessage, setInsightsMessage] = useState("");

  // CHART DATA
  const cityChartData = edaData
    ? Object.entries(edaData.city_distribution || {}).map(
        ([city, count]) => ({
          city,
          employees: Number(count),
        })
      )
    : [];

  const educationChartData = edaData
    ? Object.entries(edaData.education_distribution || {}).map(
        ([name, value]) => ({
          name,
          value: Number(value),
        })
      )
    : [];

  const paymentChartData = edaData
    ? Object.entries(edaData.payment_tier_distribution || {}).map(
        ([name, value]) => ({
          name: `Tier ${name}`,
          employees: Number(value),
        })
      )
    : [];

  const genderChartData = edaData
    ? Object.entries(edaData.gender_distribution || {}).map(
        ([name, value]) => ({
          name,
          value: Number(value),
        })
      )
    : [];

  const attritionChartData = edaData
    ? [
        {
          name: "Stayed",
          value: Number(edaData.employees_stayed || 0),
        },
        {
          name: "Left",
          value: Number(edaData.employees_left || 0),
        },
      ]
    : [];

  const chartColors = [
    "#0756A5",
    "#2688E8",
    "#75B8F5",
    "#A8D4F5",
  ];

  // RESET RESULTS WHEN A NEW FILE IS SELECTED
  const handleFileChange = (event) => {
    const file = event.target.files[0] || null;

    setSelectedFile(file);

    setUploadMessage("");
    setUploadData(null);

    setCleaningMessage("");
    setCleaningData(null);

    setEdaMessage("");
    setEdaData(null);

    setInsightsData(null);
    setInsightsMessage("");

    setAnswer("");

    setSelectedCity("All");
    setSelectedYear("All");
    setAvailableCities([]);
    setAvailableYears([]);
  };

  // FILE UPLOAD
  const handleUpload = async () => {
    if (!selectedFile) {
      setUploadMessage("Please select a CSV or Excel file.");
      return;
    }

    const formData = new FormData();
    formData.append("file", selectedFile);

    setLoading(true);
    setUploadMessage("");
    setUploadData(null);

    try {
      const response = await fetch(
        `${API_BASE_URL}/upload`,
        {
          method: "POST",
          body: formData,
        }
      );

      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.detail || "Upload failed");
      }

      setUploadData(result);
      setUploadMessage("File uploaded successfully!");
    } catch (error) {
      setUploadMessage(error.message);
    } finally {
      setLoading(false);
    }
  };

  // DATA CLEANING
  const handleCleaning = async () => {
    if (!selectedFile) {
      setCleaningMessage("Please select a CSV file first.");
      return;
    }

    if (!selectedFile.name.toLowerCase().endsWith(".csv")) {
      setCleaningMessage("Data cleaning currently supports CSV files only.");
      return;
    }

    const formData = new FormData();
    formData.append("file", selectedFile);

    setCleaningLoading(true);
    setCleaningMessage("");
    setCleaningData(null);

    try {
      const response = await fetch(
        `${API_BASE_URL}/clean?remove_duplicates=${removeDuplicates}`,
        {
          method: "POST",
          body: formData,
        }
      );

      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.detail || "Cleaning failed");
      }

      setCleaningData(result);
      setCleaningMessage("Data cleaning completed successfully!");
    } catch (error) {
      setCleaningMessage(error.message);
    } finally {
      setCleaningLoading(false);
    }
  };

  // EXPLORATORY DATA ANALYSIS
  const handleEDA = async () => {
    if (!selectedFile) {
      setEdaMessage("Please upload a CSV file first.");
      return;
    }

    if (!selectedFile.name.toLowerCase().endsWith(".csv")) {
      setEdaMessage("EDA currently supports CSV files only.");
      return;
    }

    const formData = new FormData();
    formData.append("file", selectedFile);
    formData.append("selected_city", "All");
    formData.append("selected_year", "All");

    setEdaLoading(true);
    setEdaMessage("");
    setEdaData(null);

    setSelectedCity("All");
    setSelectedYear("All");
    setAvailableCities([]);
    setAvailableYears([]);

    try {
      const response = await fetch(
        `${API_BASE_URL}/eda`,
        {
          method: "POST",
          body: formData,
        }
      );

      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.detail || "EDA failed");
      }

      setEdaData(result);

      setAvailableCities(
        Object.keys(result.city_distribution || {})
      );

      setAvailableYears(
        Object.keys(result.joining_year_distribution || {}).sort(
          (a, b) => Number(a) - Number(b)
        )
      );

      setEdaMessage("EDA completed successfully!");
    } catch (error) {
      setEdaMessage(error.message);
    } finally {
      setEdaLoading(false);
    }
  };

  // DASHBOARD FILTERS
  const applyFilters = async (city, year) => {
    if (!selectedFile) return;

    const formData = new FormData();
    formData.append("file", selectedFile);
    formData.append("selected_city", city);
    formData.append("selected_year", year);

    setEdaLoading(true);
    setEdaMessage("");

    try {
      const response = await fetch(
        `${API_BASE_URL}/eda`,
        {
          method: "POST",
          body: formData,
        }
      );

      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.detail || "Unable to filter dashboard");
      }

      setEdaData(result);

      setEdaMessage(
        `Showing data for ${
          city === "All" ? "all cities" : city
        } and ${
          year === "All" ? "all joining years" : year
        }.`
      );
    } catch (error) {
      setEdaMessage(error.message);
    } finally {
      setEdaLoading(false);
    }
  };

  const handleCityChange = (city) => {
    setSelectedCity(city);
    applyFilters(city, selectedYear);
  };

  const handleYearChange = (year) => {
    setSelectedYear(year);
    applyFilters(selectedCity, year);
  };

  // AI ASSISTANT
  const handleAssistant = async () => {
    if (!question.trim()) {
      setAnswer("Please enter a question.");
      return;
    }

    setAssistantLoading(true);
    setAnswer("");

    try {
      const response = await fetch(
        `${API_BASE_URL}/assistant/ask`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            question: question.trim(),
          }),
        }
      );

      const result = await response.json();

      if (!response.ok) {
        throw new Error(
          result.detail || "Unable to get an answer"
        );
      }

      const assistantAnswer =
        result.answer ?? result.response ?? result.message;

      setAnswer(
        assistantAnswer !== undefined
          ? typeof assistantAnswer === "string"
            ? assistantAnswer
            : JSON.stringify(assistantAnswer, null, 2)
          : "The server did not return an answer."
      );
    } catch (error) {
      setAnswer("Error: " + error.message);
    } finally {
      setAssistantLoading(false);
    }
  };

  // ADVANCED INSIGHTS
  const handleInsights = async () => {
    setInsightsLoading(true);
    setInsightsMessage("");

    try {
      const response = await fetch(
        `${API_BASE_URL}/assistant/insights`
      );

      const result = await response.json();

      if (!response.ok) {
        throw new Error(
          result.detail || "Unable to generate insights"
        );
      }

      setInsightsData(result);
      setInsightsMessage(
        "Advanced insights generated successfully!"
      );
    } catch (error) {
      setInsightsMessage(error.message);
    } finally {
      setInsightsLoading(false);
    }
  };

  // REUSABLE DISTRIBUTION DISPLAY
  const renderDistribution = (title, data) => (
    <div className="distribution-section">
      <h4>{title}</h4>

      {Object.entries(data || {}).map(([name, count]) => (
        <p key={name}>
          <strong>{name}:</strong> {count}
        </p>
      ))}
    </div>
  );

  // REUSABLE ATTRITION BREAKDOWN
  const renderAttritionBreakdown = (title, data) => (
    <div className="insight-breakdown">
      <h4>{title}</h4>

      {Object.entries(data || {}).map(([name, details]) => (
        <div className="insight-breakdown-item" key={name}>
          <strong>{name}</strong>

          <span>
            {details.left} left out of {details.total} employees
          </span>

          <span className="insight-rate">
            {details.attrition_rate}%
          </span>
        </div>
      ))}
    </div>
  );

  return (
    <div className="app">

      {/* HEADER */}
      <header className="header">
        <div className="header-content">
          <div className="header-label">BUSINESS INTELLIGENCE PLATFORM</div>
          <h1>AI-Powered Analytics Application</h1>
          <p>Transform business data into meaningful insights</p>
        </div>
      </header>

      {/* WELCOME */}
      <section className="welcome">
        <h2>Welcome to Employee Analytics</h2>
        <p>
          Upload your business dataset, clean your data, explore
          important patterns, and discover useful employee insights
          through an interactive dashboard.
        </p>
      </section>

      <main className="main-content">

        {/* DATA UPLOAD */}
        <section className="feature upload-feature">
          <div className="section-heading">
            <div>
              <h2>Data Upload</h2>
              <p>Select a CSV or Excel file to begin your analysis.</p>
            </div>
          </div>

          <input
            type="file"
            accept=".csv,.xlsx"
            onChange={handleFileChange}
          />

          {selectedFile && (
            <p className="selected-file">
              Selected file: <strong>{selectedFile.name}</strong>
            </p>
          )}

          <button onClick={handleUpload} disabled={loading}>
            {loading ? "Uploading..." : "Upload File"}
          </button>

          {uploadMessage && (
            <p className="status-message">{uploadMessage}</p>
          )}

          {uploadData && (
            <div className="upload-result">
              <h3>Upload Summary</h3>

              <p>Filename: {uploadData.filename}</p>
              <p>Total Rows: {uploadData.total_rows}</p>
              <p>Total Columns: {uploadData.total_columns}</p>
              <p>
                Columns: {(uploadData.column_names || []).join(", ")}
              </p>

              <h4>Data Preview – First 5 Rows</h4>

              <div className="table-container">
                <table>
                  <thead>
                    <tr>
                      {(uploadData.column_names || []).map((column) => (
                        <th key={column}>{column}</th>
                      ))}
                    </tr>
                  </thead>

                  <tbody>
                    {(uploadData.preview || []).map((row, index) => (
                      <tr key={index}>
                        {(uploadData.column_names || []).map((column) => (
                          <td key={column}>{row[column]}</td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </section>

        {/* DATA CLEANING */}
        <section className="feature upload-feature">
          <div className="section-heading">
            <div>
              <h2>Data Cleaning</h2>
              <p>Check data quality and prepare your dataset.</p>
            </div>
          </div>

          <label className="checkbox-label">
            <input
              type="checkbox"
              checked={removeDuplicates}
              onChange={(e) => setRemoveDuplicates(e.target.checked)}
            />
            Remove duplicate rows
          </label>

          <button
            onClick={handleCleaning}
            disabled={cleaningLoading}
          >
            {cleaningLoading ? "Cleaning..." : "Clean Data"}
          </button>

          {cleaningMessage && (
            <p className="status-message">{cleaningMessage}</p>
          )}

          {cleaningData && (
            <div className="upload-result">
              <h3>Cleaning Summary</h3>

              <p>Original Rows: {cleaningData.original_rows}</p>
              <p>Cleaned Rows: {cleaningData.cleaned_rows}</p>
              <p>
                Duplicate Rows Detected:{" "}
                {cleaningData.duplicate_rows_detected}
              </p>
              <p>
                Duplicate Rows Removed:{" "}
                {cleaningData.duplicate_rows_removed}
              </p>

              <h4>Missing Values</h4>
              {Object.entries(cleaningData.missing_values || {}).map(
                ([column, count]) => (
                  <p key={column}>
                    {column}: {count}
                  </p>
                )
              )}

              <h4>Invalid Numeric Values</h4>
              {Object.entries(
                cleaningData.invalid_numeric_values || {}
              ).map(([column, count]) => (
                <p key={column}>
                  {column}: {count}
                </p>
              ))}

              <h4>Cleaned Data Preview – First 5 Rows</h4>

              <div className="table-container">
                <table>
                  <thead>
                    <tr>
                      {Object.keys(
                        cleaningData.cleaned_preview?.[0] || {}
                      ).map((column) => (
                        <th key={column}>{column}</th>
                      ))}
                    </tr>
                  </thead>

                  <tbody>
                    {(cleaningData.cleaned_preview || []).map(
                      (row, index) => (
                        <tr key={index}>
                          {Object.keys(row).map((column) => (
                            <td key={column}>{row[column]}</td>
                          ))}
                        </tr>
                      )
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </section>

        {/* EXPLORATORY DATA ANALYSIS */}
        <section className="feature upload-feature">
          <div className="section-heading">
            <div>
              <h2>Exploratory Data Analysis</h2>
              <p>
                Analyze your dataset and discover important patterns.
              </p>
            </div>
          </div>

          <button onClick={handleEDA} disabled={edaLoading}>
            {edaLoading ? "Analyzing..." : "Run EDA"}
          </button>

          {edaMessage && (
            <p className="status-message">{edaMessage}</p>
          )}

          {edaData && (
            <div className="upload-result">
              <h3>Employee Analysis Summary</h3>

              <p>Total Employees: {edaData.total_employees}</p>
              <p>Average Employee Age: {edaData.average_employee_age}</p>
              <p>Employees Left: {edaData.employees_left}</p>
              <p>Employees Stayed: {edaData.employees_stayed}</p>
              <p>Attrition Percentage: {edaData.attrition_percentage}%</p>

              <div className="distribution-grid">
                {renderDistribution(
                  "Employees by City",
                  edaData.city_distribution
                )}

                {renderDistribution(
                  "Education Distribution",
                  edaData.education_distribution
                )}

                {renderDistribution(
                  "Payment Tier Distribution",
                  edaData.payment_tier_distribution
                )}

                {renderDistribution(
                  "Gender Distribution",
                  edaData.gender_distribution
                )}
              </div>
            </div>
          )}
        </section>

        {/* INTERACTIVE EMPLOYEE DASHBOARD */}
        {edaData && (
          <section className="feature dashboard-feature">
            <div className="section-heading">
              <div>
                <h2>Interactive Employee Dashboard</h2>
                <p>
                  View employee statistics and explore interactive charts.
                </p>
              </div>
            </div>

            {/* DASHBOARD KPI CARDS */}
            <div className="cards">
              <div className="card">
                <h3>Total Employees</h3>
                <h2>
                  {Number(edaData.total_employees).toLocaleString()}
                </h2>
              </div>

              <div className="card">
                <h3>Average Age</h3>
                <h2>{edaData.average_employee_age}</h2>
              </div>

              <div className="card">
                <h3>Attrition Rate</h3>
                <h2>{edaData.attrition_percentage}%</h2>
              </div>
            </div>

            {/* DASHBOARD FILTERS */}
            <div className="chart-box">
              <h3>Dashboard Filters</h3>

              <div className="filter-grid">
                <div>
                  <label htmlFor="cityFilter">Filter by City</label>
                  <select
                    id="cityFilter"
                    value={selectedCity}
                    onChange={(e) => handleCityChange(e.target.value)}
                    disabled={edaLoading}
                  >
                    <option value="All">All Cities</option>
                    {availableCities.map((city) => (
                      <option key={city} value={city}>
                        {city}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label htmlFor="yearFilter">
                    Filter by Joining Year
                  </label>
                  <select
                    id="yearFilter"
                    value={selectedYear}
                    onChange={(e) => handleYearChange(e.target.value)}
                    disabled={edaLoading}
                  >
                    <option value="All">All Years</option>
                    {availableYears.map((year) => (
                      <option key={year} value={year}>
                        {year}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              {edaLoading && <p>Updating dashboard...</p>}
              {!edaLoading && <p>{edaMessage}</p>}
            </div>

            {/* EMPLOYEES BY CITY */}
            <div className="chart-box">
              <h3>Employees by City</h3>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={cityChartData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="city" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Bar
                    dataKey="employees"
                    fill="#0756A5"
                    name="Employees"
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>

            {/* EDUCATION DISTRIBUTION */}
            <div className="chart-box">
              <h3>Education Distribution</h3>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={educationChartData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Bar
                    dataKey="value"
                    fill="#2688E8"
                    name="Employees"
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>

            {/* PAYMENT TIER DISTRIBUTION */}
            <div className="chart-box">
              <h3>Payment Tier Distribution</h3>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={paymentChartData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Bar
                    dataKey="employees"
                    fill="#75B8F5"
                    name="Employees"
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>

            {/* GENDER DISTRIBUTION */}
            <div className="chart-box">
              <h3>Gender Distribution</h3>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={genderChartData}
                    dataKey="value"
                    nameKey="name"
                    cx="50%"
                    cy="50%"
                    outerRadius={100}
                    label
                  >
                    {genderChartData.map((entry, index) => (
                      <Cell
                        key={entry.name}
                        fill={chartColors[index % chartColors.length]}
                      />
                    ))}
                  </Pie>
                  <Tooltip />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            </div>

            {/* EMPLOYEE ATTRITION */}
            <div className="chart-box">
              <h3>Employee Attrition</h3>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={attritionChartData}
                    dataKey="value"
                    nameKey="name"
                    cx="50%"
                    cy="50%"
                    outerRadius={100}
                    label
                  >
                    {attritionChartData.map((entry, index) => (
                      <Cell
                        key={entry.name}
                        fill={index === 0 ? "#2688E8" : "#0756A5"}
                      />
                    ))}
                  </Pie>
                  <Tooltip />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </section>
        )}

        {/* AI ASSISTANT */}
        <section className="feature assistant-feature">
          <div className="section-heading">
            <div>
              <h2>AI Assistant</h2>
              <p>
                Ask questions about employee data and get answers.
              </p>
            </div>
          </div>

          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !assistantLoading) {
                handleAssistant();
              }
            }}
            placeholder="Example: How many employees are there?"
          />

          <button
            onClick={handleAssistant}
            disabled={assistantLoading}
          >
            {assistantLoading ? "Thinking..." : "Ask Question"}
          </button>

          {answer && (
            <div className="upload-result">
              <h3>Assistant Answer</h3>
              <p className="assistant-answer">{answer}</p>
            </div>
          )}
        </section>

        {/* ADVANCED EMPLOYEE INSIGHTS */}
        <section className="feature insights-feature">
          <div className="section-heading">
            <div>
              <h2>Advanced Employee Insights</h2>
              <p>
                Discover employee trends, attrition patterns,
                and data-driven recommendations.
              </p>
            </div>
          </div>

          <p className="insights-note">
            These insights are calculated from the latest uploaded dataset.
          </p>

          <button
            onClick={handleInsights}
            disabled={insightsLoading}
          >
            {insightsLoading
              ? "Generating Insights..."
              : "Generate Advanced Insights"}
          </button>

          {insightsMessage && (
            <p className="status-message">{insightsMessage}</p>
          )}

          {insightsData && (
            <div className="advanced-insights">

              {/* INSIGHT KPI CARDS */}
              <div className="insight-cards">
                <div className="insight-card">
                  <h4>Total Employees</h4>
                  <h2>
                    {Number(
                      insightsData.total_employees
                    ).toLocaleString()}
                  </h2>
                </div>

                <div className="insight-card">
                  <h4>Average Age</h4>
                  <h2>{insightsData.average_age} years</h2>
                </div>

                <div className="insight-card">
                  <h4>Employees Left</h4>
                  <h2>{insightsData.employees_left}</h2>
                </div>

                <div className="insight-card">
                  <h4>Attrition Rate</h4>
                  <h2>{insightsData.attrition_rate}%</h2>
                </div>
              </div>

              {/* KEY FINDINGS */}
              <div className="chart-box">
                <h3>Key Analytical Findings</h3>

                <div className="insight-list">
                  {(insightsData.insights || []).map(
                    (insight, index) => (
                      <div className="insight-item" key={index}>
                        <p>{insight}</p>
                      </div>
                    )
                  )}
                </div>
              </div>

              {/* RECOMMENDATIONS */}
              <div className="chart-box">
                <h3>Business Recommendations</h3>

                <div className="recommendation-list">
                  {(insightsData.recommendations || []).map(
                    (recommendation, index) => (
                      <div
                        className="recommendation-item"
                        key={index}
                      >
                        <span>✓</span>
                        <p>{recommendation}</p>
                      </div>
                    )
                  )}
                </div>
              </div>

              {/* ATTRITION ANALYSIS */}
              <div className="chart-box">
                <h3>Detailed Attrition Analysis</h3>

                {renderAttritionBreakdown(
                  "Attrition by City",
                  insightsData.city_attrition
                )}

                {renderAttritionBreakdown(
                  "Attrition by Gender",
                  insightsData.gender_attrition
                )}

                {renderAttritionBreakdown(
                  "Attrition by Education",
                  insightsData.education_attrition
                )}

                {renderAttritionBreakdown(
                  "Attrition by Payment Tier",
                  insightsData.payment_attrition
                )}

                {renderAttritionBreakdown(
                  "Attrition by Experience",
                  insightsData.experience_attrition
                )}
              </div>
            </div>
          )}
        </section>

      </main>

      {/* FOOTER */}
      <footer className="footer">
        <p>AI-Powered Analytics Application | Employee Data Analysis</p>
      </footer>
    </div>
  );
}

export default App;
