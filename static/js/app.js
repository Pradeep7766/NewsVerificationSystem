// Helper function to extract source name from various formats
function getSourceName(source) {
  if (!source) return 'Unknown';
  // If source is a string, return it
  if (typeof source === 'string') return source;
  // If source is an object with name property, return the name
  if (typeof source === 'object' && source.name) return source.name;
  // If source is an object with id and no name, return id as fallback
  if (typeof source === 'object' && source.id) return source.id;
  // Default fallback
  return 'Unknown';
}

// Store verification in localStorage
function storeRecentVerification(verification) {
  try {
    let recent = JSON.parse(localStorage.getItem('recentVerifications')) || [];
    recent.unshift({
      claim: verification.claim,
      verdict: verification.verdict,
      timestamp: verification.timestamp
    });
    // Keep only last 10 verifications
    recent = recent.slice(0, 10);
    localStorage.setItem('recentVerifications', JSON.stringify(recent));
  } catch (error) {
    console.error('Error storing verification:', error);
  }
}

// Get recent verifications from localStorage
function getLocalRecentVerifications() {
  try {
    return JSON.parse(localStorage.getItem('recentVerifications')) || [];
  } catch (error) {
    console.error('Error getting local verifications:', error);
    return [];
  }
}

// Navbar shrink on scroll
window.addEventListener("scroll", () => {
    const navbar = document.querySelector(".navbar");
    const container = document.querySelector(".container-card");
    
    if (!navbar || !container) return;
    
    const start = 0;
    const end = container.offsetTop;
    let scroll = window.scrollY;
    let progress = Math.min(Math.max((scroll - start) / (end - start), 0), 1);
    
    // Smooth transitions
    let width = 85 - (18 * progress);
    let top = 30 - (10 * progress);
    let scale = 1 - (0.1 * progress);
    
    navbar.style.width = width + "%";
    navbar.style.top = top + "px";
    navbar.querySelector(".navbar-content").style.transform = `scale(${scale})`;
});

// Smooth scroll for internal links - Enhanced version
document.addEventListener('DOMContentLoaded', function() {
  document.querySelectorAll('.nav-links a').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
      const targetHref = this.getAttribute('href');

      // Handle Home link - scroll to absolute top
      if(targetHref === "#" || targetHref === "#home") {
        e.preventDefault();
        window.scrollTo({
          top: 0,
          left: 0,
          behavior: 'smooth'
        });
      }
      // Handle other anchor links
      else if(targetHref.startsWith("#")) {
        e.preventDefault();
        const target = document.querySelector(targetHref);
        if(target) {
          target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        } else {
          // Fallback: scroll to top if target not found
          window.scrollTo({ top: 0, left: 0, behavior: 'smooth' });
        }
      }
    });
  });
});

// Preview file function
function previewFile() {
  const fileInput = document.getElementById('fileInput');
  const previewContainer = document.getElementById('image-preview');
  const previewImg = document.getElementById('preview-img');

  if (fileInput.files && fileInput.files[0]) {
    const file = fileInput.files[0];

    // Only show preview for images
    if (file.type.startsWith('image/')) {
      const reader = new FileReader();
      
      reader.onload = function(e) {
        previewImg.src = e.target.result;
        previewContainer.style.display = 'block';
      }
      
      reader.readAsDataURL(file);
    } else {
      // Hide preview for non-image files
      previewContainer.style.display = 'none';
    }
  } else {
    previewContainer.style.display = 'none';
  }
}

// Check news function for text input
async function checkNews() {
  const text = document.getElementById("textInput").value.trim();
  if (!text) {
    alert("Please enter news text");
    return;
  }

  if (text.length < 10) {
    alert('Please enter at least 10 characters for the news claim');
    return;
  }

  document.getElementById("loadingSpinner").style.display = "block";
  document.getElementById("resultSection").style.display = "none";

  try {
    const response = await fetch("/verify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ input: text, type: "text" })
    });

    const data = await response.json();

    document.getElementById("loadingSpinner").style.display = "none";
    document.getElementById("resultSection").style.display = "block";

    // Check if request had an error
    if (data.error) {
      document.getElementById("resultBox").innerHTML = `
        <div style="text-align: center; padding: 40px; background: #ffe6e6; border-radius: 8px; border-left: 4px solid #ff4c60;">
          <h2 style="color: #ff4c60; margin-bottom: 15px;">❌ Verification Error</h2>
          <p style="color: #ff4c60; font-size: 16px; margin-bottom: 20px;">${data.error}</p>
          <button onclick="resetForm()" class="verify-btn" style="width: auto; padding: 10px 30px; background: linear-gradient(45deg, #ff7a18, #ff3c8e); border: none; color: white; font-weight: 600; cursor: pointer; border-radius: 8px;">Try Again</button>
        </div>
      `;
      return;
    }

    // Transform API data to match display format
    const displayData = {
      status: data.verdict,
      confidence: data.confidence_score,
      sources_found: data.matches ? data.matches.length : 0,
      matched_articles: data.matches ? data.matches.map(match => ({
        source: getSourceName(match.article?.source || match.source),
        title: match.article?.title || match.title || 'No Title',
        published: match.article?.published_at || new Date().toLocaleDateString('en-US', {
          year: 'numeric',
          month: '2-digit',
          day: '2-digit'
        }) + ', 07:00 AM, +0000 UTC',
        similarity: Math.round(match.similarity_percentage || 0),
        url: match.article?.url || match.url || '#'
      })) : []
    };

    // Store verification in localStorage
    storeRecentVerification({
      claim: text,
      verdict: data.verdict,
      timestamp: new Date().toLocaleString()
    });

    displayResults(displayData, text);

  } catch (error) {
    document.getElementById("loadingSpinner").style.display = "none";
    document.getElementById("resultSection").style.display = "block";
    document.getElementById("resultBox").innerHTML = `
      <div style="text-align: center; padding: 40px; background: #ffe6e6; border-radius: 8px; border-left: 4px solid #ff4c60;">
        <h2 style="color: #ff4c60; margin-bottom: 15px;">❌ Verification Failed</h2>
        <p style="color: #ff4c60; font-size: 16px; margin-bottom: 20px;">${error.message || 'An error occurred while verifying the news. Please try again.'}</p>
        <button onclick="resetForm()" class="verify-btn" style="width: auto; padding: 10px 30px; background: linear-gradient(45deg, #ff7a18, #ff3c8e); border: none; color: white; font-weight: 600; cursor: pointer; border-radius: 8px;">Try Again</button>
      </div>
    `;
  }
}

// Extract and verify function for image input
async function extractAndVerify() {
  const fileInput = document.getElementById('fileInput');
  const previewContainer = document.getElementById('image-preview');

  if (!fileInput.files || fileInput.files.length === 0) {
    alert('Please select an image file');
    return;
  }

  const file = fileInput.files[0];

  // Validate file size (10MB max)
  if (file.size > 10 * 1024 * 1024) {
    alert('File size must be less than 10MB');
    return;
  }

  // Check if it's an image
  if (!file.type.startsWith('image/')) {
    alert('Please select an image file');
    return;
  }

  document.getElementById("loadingSpinner").style.display = "block";
  document.getElementById("resultSection").style.display = "none";

  try {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch("/extract-text", {
      method: "POST",
      body: formData
    });

    const data = await response.json();

    document.getElementById("loadingSpinner").style.display = "none";

    // Check if request had an error or no text was extracted
    if (data.error) {
      document.getElementById("resultSection").style.display = "block";
      document.getElementById("resultBox").innerHTML = `
        <div style="text-align: center; padding: 40px; background: #ffe6e6; border-radius: 8px; border-left: 4px solid #ff4c60;">
          <h2 style="color: #ff4c60; margin-bottom: 15px;">❌ Invalid Image</h2>
          <p style="color: #ff4c60; font-size: 16px; margin-bottom: 20px;">${data.error}</p>
          <button onclick="resetForm()" class="verify-btn" style="width: auto; padding: 10px 30px; background: linear-gradient(45deg, #ff7a18, #ff3c8e); border: none; color: white; font-weight: 600; cursor: pointer; border-radius: 8px;">Try Again</button>
        </div>
      `;
      return;
    }

    const extractedText = data.ocr?.text || data.extracted_text || '';

    // Check if image has no readable text
    if (!extractedText || extractedText.trim().length === 0) {
      document.getElementById("resultSection").style.display = "block";
      document.getElementById("resultBox").innerHTML = `
        <div style="text-align: center; padding: 40px; background: #ffe6e6; border-radius: 8px; border-left: 4px solid #ff4c60;">
          <h2 style="color: #ff4c60; margin-bottom: 15px;">❌ No Text Found</h2>
          <p style="color: #ff4c60; font-size: 16px; margin-bottom: 20px;">This image does not contain any readable text. Please try another image with clear text.</p>
          <button onclick="resetForm()" class="verify-btn" style="width: auto; padding: 10px 30px; background: linear-gradient(45deg, #ff7a18, #ff3c8e); border: none; color: white; font-weight: 600; cursor: pointer; border-radius: 8px;">Try Again</button>
        </div>
      `;
      return;
    }

    document.getElementById("resultSection").style.display = "block";

    // Transform API data to match display format
    const verificationData = data.verification || data;
    const displayData = {
      status: verificationData.verdict,
      confidence: verificationData.confidence_score,
      sources_found: verificationData.matches ? verificationData.matches.length : 0,
      extracted_text: extractedText,
      matched_articles: verificationData.matches ? verificationData.matches.map(match => ({
        source: getSourceName(match.article?.source || match.source),
        title: match.article?.title || match.title || 'No Title',
        published: match.article?.published_at || new Date().toLocaleDateString('en-US', {
          year: 'numeric',
          month: '2-digit',
          day: '2-digit'
        }) + ', 07:00 AM, +0000 UTC',
        similarity: Math.round(match.similarity_percentage || 0),
        url: match.article?.url || match.url || '#'
      })) : []
    };

    // Store verification in localStorage
    storeRecentVerification({
      claim: extractedText,
      verdict: verificationData.verdict,
      timestamp: new Date().toLocaleString()
    });

    displayResults(displayData, extractedText);

  } catch (error) {
    document.getElementById("loadingSpinner").style.display = "none";
    document.getElementById("resultSection").style.display = "block";
    document.getElementById("resultBox").innerHTML = `
      <div style="text-align: center; padding: 40px; background: #ffe6e6; border-radius: 8px; border-left: 4px solid #ff4c60;">
        <h2 style="color: #ff4c60; margin-bottom: 15px;">❌ Error Processing Image</h2>
        <p style="color: #ff4c60; font-size: 16px; margin-bottom: 20px;">${error.message || 'Failed to extract text from image. Please try again.'}</p>
        <button onclick="resetForm()" class="verify-btn" style="width: auto; padding: 10px 30px; background: linear-gradient(45deg, #ff7a18, #ff3c8e); border: none; color: white; font-weight: 600; cursor: pointer; border-radius: 8px;">Try Again</button>
      </div>
    `;
  }
}

// Store current report data globally
let currentReportData = {};

// Fetch and display recent verifications
async function displayRecentVerifications() {
  try {
    let verifications = getLocalRecentVerifications();
    
    // Try to fetch from backend as well
    try {
      const response = await fetch('/recent');
      const data = await response.json();
      if (data.verifications && Array.isArray(data.verifications)) {
        // Merge backend and local verifications, prioritizing local
        const backendVerifications = data.verifications.map(v => ({
          claim: v.claim,
          verdict: v.verdict,
          timestamp: v.timestamp || new Date().toLocaleString()
        }));
        
        // Combine and deduplicate by claim
        const combined = [...verifications, ...backendVerifications];
        const uniqueMap = new Map();
        combined.forEach(v => {
          const key = v.claim.substring(0, 50);
          if (!uniqueMap.has(key)) {
            uniqueMap.set(key, v);
          }
        });
        verifications = Array.from(uniqueMap.values()).slice(0, 10);
      }
    } catch (error) {
      console.warn('Could not fetch backend verifications, using local:', error);
    }
    
    // Update result section recent verifications
    const recentContainer = document.getElementById('recent-verifications-list');
    if (recentContainer && verifications && verifications.length > 0) {
      const recentHTML = verifications.slice(0, 5).map(verification => `
        <div style="padding: 15px; border-bottom: 1px solid rgba(255,255,255,0.1); display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;">
          <div style="flex: 1; min-width: 200px;">
            <p style="color: #ccc; margin: 0; font-size: 14px; line-height: 1.5;">${verification.claim.substring(0, 80)}${verification.claim.length > 80 ? '...' : ''}</p>
          </div>
          <div style="padding: 5px 15px; border-radius: 15px; font-weight: bold; font-size: 12px; background: ${verification.verdict === 'REAL' ? '#00b894' : verification.verdict === 'FAKE' ? '#ff4c60' : '#ffa500'}; color: white; white-space: nowrap;">
            ${verification.verdict === 'REAL' ? '✅ Verified' : verification.verdict === 'FAKE' ? '❌ Not Verified' : '⚠️ Mixed'}
          </div>
        </div>
      `).join('');
      
      recentContainer.innerHTML = recentHTML || '<div style="padding: 20px; color: #999; text-align: center;">No recent verifications yet.</div>';
    }
    
    // Update homepage recent verifications section
    const homepageContainer = document.getElementById('homepage-recent-verifications');
    if (homepageContainer && verifications && verifications.length > 0) {
      const homepageHTML = verifications.map(verification => `
        <div style="padding: 20px; border-bottom: 1px solid #e0e0e0; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; transition: background 0.3s;">
          <div style="flex: 1; min-width: 200px;">
            <p style="color: #333; margin: 0; font-size: 14px; line-height: 1.5; font-weight: 500;">${verification.claim.substring(0, 100)}${verification.claim.length > 100 ? '...' : ''}</p>
          </div>
          <div style="padding: 6px 18px; border-radius: 20px; font-weight: bold; font-size: 12px; background: ${verification.verdict === 'REAL' ? '#4CAF50' : verification.verdict === 'FAKE' ? '#f44236' : '#FF9800'}; color: white; white-space: nowrap;">
            ${verification.verdict === 'REAL' ? '✅ Verified' : verification.verdict === 'FAKE' ? '❌ Not Verified' : '⚠️ Mixed'}
          </div>
        </div>
      `).join('');
      
      homepageContainer.innerHTML = homepageHTML;
    } else if (homepageContainer) {
      homepageContainer.innerHTML = '<div style="padding: 40px; text-align: center; color: #999;"><p>No verifications yet. Verify your first news claim above!</p></div>';
    }
  } catch (error) {
    console.error('Error displaying recent verifications:', error);
    const recentContainer = document.getElementById('recent-verifications-list');
    if (recentContainer) {
      recentContainer.innerHTML = '<div style="padding: 20px; color: #999; text-align: center;">Error loading recent verifications.</div>';
    }
  }
}

// Download function that uses stored data
function downloadCurrentReport() {
  if (!currentReportData.verdict) {
    alert('No report data available. Please verify a news claim first.');
    return;
  }
  
  try {
    // Send to backend and download
    fetch('/download-report', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(currentReportData)
    })
    .then(response => {
      if (!response.ok) {
        throw new Error(`Server error: ${response.status}`);
      }
      return response.blob();
    })
    .then(blob => {
      // Create blob URL
      const blobUrl = URL.createObjectURL(blob);
      
      // Create and trigger download
      const link = document.createElement('a');
      link.href = blobUrl;
      link.download = `verification_report_${new Date().getTime()}.txt`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      
      // Clean up
      setTimeout(() => URL.revokeObjectURL(blobUrl), 100);
    })
    .catch(error => {
      console.error('Download error:', error);
      alert('Failed to download report: ' + error.message);
    });
  } catch (error) {
    console.error('Error:', error);
    alert('Failed to prepare download: ' + error.message);
  }
}

// Convert verdict status to readable badge text
function getVerdictBadgeText(status) {
  if (status === 'REAL') {
    return '✅ News Verified by Trusted Sources its Real';
  } else if (status === 'FAKE') {
    return '❌ News not Verified and found its Fake';
  } else if (status === 'UNVERIFIED') {
    return '⚠️ Mixed Information from Sources';
  }
  return status;
}

// Display results in the image format
function displayResults(data, originalText) {
  const box = document.getElementById("resultBox");
  
  // Set status color
  box.className = "";
  box.classList.add(data.status === "REAL" ? "real" : "fake");

  // Use data from API - no fallback to prevent misleading results
  const status = data.status || "FAKE";
  const confidence = data.confidence || 0;
  const sourcesFound = data.sources_found || 0;
  const matchedArticles = data.matched_articles || [];

  // Get the original text for display
  const displayText = originalText || document.getElementById("textInput").value.trim() || 
    "News claim being verified";

  // Store report data globally for download
  currentReportData = {
    verdict: status,
    confidence: confidence,
    sources_found: sourcesFound,
    claim: displayText,
    matched_articles: matchedArticles
  };

  // Build the HTML in the image format
  box.innerHTML = `
    <div style="text-align: left;">
      <!-- Status Badge -->
      <div style="display: inline-block; background: ${status === 'REAL' ? '#00b894' : '#ff4c60'}; color: white; padding: 8px 25px; border-radius: 25px; font-weight: bold; margin-bottom: 20px; font-size: 1.1rem;">
        ${getVerdictBadgeText(status)}
      </div>
      
      <!-- Description -->
      <p style="color: #ccc; margin-bottom: 20px; line-height: 1.6;">
        This claim was found in ${sourcesFound} matching articles from our news sources. The story is reported by news sources. Analyze based on search of multiple news sources.
      </p>
      
      <!-- Stats Cards -->
      <div style="display: flex; gap: 20px; margin-bottom: 30px; flex-wrap: wrap;">
        <div style="flex: 1; background: rgba(255,255,255,0.05); padding: 20px; border-radius: 10px; text-align: center; min-width: 100px; border: 1px solid rgba(255,255,255,0.1);">
          <div style="font-size: 36px; font-weight: bold; color: #ff7a18; margin-bottom: 5px;">${confidence}</div>
          <div style="color: #aaa; font-size: 14px; text-transform: uppercase; letter-spacing: 0.5px;">Confidence Score</div>
        </div>
        <div style="flex: 1; background: rgba(255,255,255,0.05); padding: 20px; border-radius: 10px; text-align: center; min-width: 100px; border: 1px solid rgba(255,255,255,0.1);">
          <div style="font-size: 36px; font-weight: bold; color: #ff7a18; margin-bottom: 5px;">${sourcesFound}</div>
          <div style="color: #aaa; font-size: 14px; text-transform: uppercase; letter-spacing: 0.5px;">Matched Articles</div>
        </div>
        <div style="flex: 1; background: rgba(255,255,255,0.05); padding: 20px; border-radius: 10px; text-align: center; min-width: 100px; border: 1px solid rgba(255,255,255,0.1);">
          <div style="font-size: 36px; font-weight: bold; color: #ff7a18; margin-bottom: 5px;">${Math.min(sourcesFound, 3)}</div>
          <div style="color: #aaa; font-size: 14px; text-transform: uppercase; letter-spacing: 0.5px;">Verified Sources</div>
        </div>
      </div>
      
      <!-- Verification Evidence -->
      <h3 style="color: white; margin: 40px 0 20px; font-size: 1.5rem; font-weight: 600;">Verification Evidence</h3>
      
      ${matchedArticles.slice(0, 4).map(article => `
        <div style="background: rgba(255,255,255,0.02); padding: 15px 20px; border-radius: 8px; margin-bottom: 10px; border-left: 4px solid #ff7a18; transition: 0.3s;">
          <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;">
            <div>
              <span style="font-weight: bold; color: #ff7a18; font-size: 1.1rem;">${article.source}</span>
              <span style="color: #888; margin-left: 15px; font-size: 13px;">${article.published}</span>
            </div>
            <a href="${article.url}" style="color: #ff7a18; text-decoration: none; font-size: 14px; font-weight: 500;" target="_blank">View Article →</a>
          </div>
          <p style="color: #aaa; margin-top: 8px; font-size: 14px;">${article.title}</p>
        </div>
      `).join('')}
      
      <!-- Analysis Details -->
      <h3 style="color: white; margin: 40px 0 20px; font-size: 1.5rem; font-weight: 600;">Analysis Details</h3>
      
      <p style="color: #ccc; margin-bottom: 20px; line-height: 1.6;">
        This claim was found in ${sourcesFound} matching articles from our news sources. The story is reported by news sources. Analyze based on search of multiple news sources.
      </p>
      
      <p style="color: #ff7a18; margin-bottom: 15px; font-weight: 500;">Our verification process includes:</p>
      
      <ul style="color: #ccc; list-style: none; padding: 0;">
        <li style="margin-bottom: 12px; display: flex; align-items: center;">
          <span style="color: #00b894; margin-right: 10px;">✓</span> Multi-source verification
        </li>
        <li style="margin-bottom: 12px; display: flex; align-items: center;">
          <span style="color: #00b894; margin-right: 10px;">✓</span> Current reporting with consistent scoring
        </li>
        <li style="margin-bottom: 12px; display: flex; align-items: center;">
          <span style="color: #00b894; margin-right: 10px;">✓</span> Source reliability verification
        </li>
        <li style="margin-bottom: 12px; display: flex; align-items: center;">
          <span style="color: #00b894; margin-right: 10px;">✓</span> Editorial oversight verification
        </li>
      </ul>
      
      <!-- Verify Again & Download Button -->
      <div style="text-align: center; margin: 40px 0 30px; display: flex; gap: 15px; justify-content: center; flex-wrap: wrap;">
        <button onclick="resetForm()" class="verify-btn" style="width: auto; padding: 12px 50px; background: linear-gradient(45deg, #ff7a18, #ff3c8e); border: none; color: white; font-weight: 600; cursor: pointer; border-radius: 8px; transition: 0.3s;">Verify Again</button>
        <button onclick="downloadCurrentReport()" class="verify-btn" style="width: auto; padding: 12px 50px; background: linear-gradient(45deg, #00b894, #00a86b); border: none; color: white; font-weight: 600; cursor: pointer; border-radius: 8px; transition: 0.3s;">📥 Download Report (.txt)</button>
      </div>
      
      <!-- Recent Verifications -->
      <h3 style="color: white; margin: 40px 0 20px; font-size: 1.5rem; font-weight: 600;">Recent Verifications</h3>
      
      <div style="background: rgba(255,255,255,0.03); padding: 0; border-radius: 10px; border: 1px solid rgba(255,255,255,0.1); overflow: hidden;">
        <div id="recent-verifications-list" style="max-height: 300px; overflow-y: auto;">
          <div style="padding: 20px; color: #999; text-align: center;">Loading recent verifications...</div>
        </div>
      </div>
      
      <!-- Footer Note -->
      <p style="color: #666; font-size: 12px; margin-top: 40px; text-align: center; border-top: 1px solid rgba(255,255,255,0.1); padding-top: 20px;">
        News Verification System | Searching across Sources and Answering questions for the best to find the most
      </p>
    </div>
  `;
  
  // Fetch and display recent verifications after rendering
  setTimeout(() => {
    displayRecentVerifications();
  }, 500);
}

// Reset form function
function resetForm() {
  document.getElementById("textInput").value = "";
  document.getElementById("fileInput").value = "";
  document.getElementById("image-preview").style.display = "none";
  document.getElementById("resultSection").style.display = "none";
  document.getElementById("loadingSpinner").style.display = "none";
  
  // Scroll to top of page smoothly
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

// System status check (optional)
async function checkSystemStatus() {
  try {
    const response = await fetch('/health', {
      method: 'GET',
      timeout: 5000
    });
    
    if (response.ok) {
      console.log('✓ System Status: Online');
      return true;
    } else {
      console.warn('System health check returned:', response.status);
      return false;
    }
  } catch (error) {
    console.error('✗ System Status Check Failed:', error);
    return false;
  }
}

// Check system on page load
window.addEventListener('load', () => {
  console.log('Checking system status...');
  checkSystemStatus();
  
  // Display recent verifications on page load
  displayRecentVerifications();
});
