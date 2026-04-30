/**
 * Krishna Guidance Service
 * Communicates with the Hey Parth Backend for structured spiritual guidance.
 */

const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

export const getKrishnaResponse = async (userMessage) => {
  try {
    const response = await fetch(`${API_BASE}/api/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        message: userMessage
      })
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.error || "Failed to get response from server");
    }

    const data = await response.json();
    return {
      success: true,
      messages: data.messages || [],
      language: data.language
    };

  } catch (error) {
    console.error("Spiritual API Error:", error);
    throw error;
  }
};
