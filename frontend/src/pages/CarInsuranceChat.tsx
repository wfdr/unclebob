import React, { useState, useRef, useEffect, useCallback } from 'react';

interface Message {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  type?: 'text' | 'options' | 'searching' | 'results';
  options?: string[];
  results?: InsuranceQuote[];
}

interface UserDetails {
  name: string;
  age: string;
  carMake: string;
  carModel: string;
  carYear: string;
  drivingYears: string;
  postcode: string;
  coverageType: string;
  annualMileage: string;
  hasNoClaims: string;
}

interface InsuranceQuote {
  id: string;
  provider: string;
  logo: string;
  monthlyPrice: number;
  annualPrice: number;
  coverageType: string;
  excess: number;
  features: string[];
  rating: number;
  reviewCount: number;
}

type ConversationStep =
  | 'greeting'
  | 'name'
  | 'age'
  | 'car_make'
  | 'car_model'
  | 'car_year'
  | 'driving_years'
  | 'postcode'
  | 'coverage_type'
  | 'annual_mileage'
  | 'no_claims'
  | 'searching'
  | 'results';

const DUMMY_PROVIDERS: Omit<InsuranceQuote, 'monthlyPrice' | 'annualPrice' | 'excess'>[] = [
  {
    id: '1',
    provider: 'SafeDrive Insurance',
    logo: '🛡️',
    coverageType: 'Comprehensive',
    features: ['24/7 Roadside Assistance', 'Courtesy Car', 'Windscreen Cover', 'Personal Accident Cover'],
    rating: 4.7,
    reviewCount: 12453,
  },
  {
    id: '2',
    provider: 'QuickQuote Auto',
    logo: '⚡',
    coverageType: 'Comprehensive',
    features: ['No Claims Discount Protection', 'Legal Expenses Cover', 'Key Cover', 'Breakdown Cover'],
    rating: 4.5,
    reviewCount: 8921,
  },
  {
    id: '3',
    provider: 'BudgetCar Cover',
    logo: '💰',
    coverageType: 'Comprehensive',
    features: ['Basic Roadside Assistance', 'Windscreen Cover', 'Third Party Cover'],
    rating: 4.2,
    reviewCount: 15678,
  },
  {
    id: '4',
    provider: 'PremiumProtect',
    logo: '👑',
    coverageType: 'Comprehensive',
    features: ['Unlimited Mileage', 'New Car Replacement', 'European Cover', 'Protected NCB', 'Motor Legal Protection'],
    rating: 4.8,
    reviewCount: 6234,
  },
  {
    id: '5',
    provider: 'EcoInsure',
    logo: '🌿',
    coverageType: 'Comprehensive',
    features: ['Carbon Offset', 'Green Repairs', 'Courtesy Electric Car', 'Roadside Assistance'],
    rating: 4.4,
    reviewCount: 3421,
  },
];

const CAR_MAKES = ['Audi', 'BMW', 'Ford', 'Honda', 'Mercedes', 'Nissan', 'Tesla', 'Toyota', 'Volkswagen', 'Other'];
const COVERAGE_TYPES = ['Comprehensive', 'Third Party Fire & Theft', 'Third Party Only'];
const MILEAGE_OPTIONS = ['Under 5,000', '5,000 - 10,000', '10,000 - 15,000', '15,000 - 20,000', 'Over 20,000'];

const CarInsuranceChat: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [currentStep, setCurrentStep] = useState<ConversationStep>('greeting');
  const [userDetails, setUserDetails] = useState<UserDetails>({
    name: '',
    age: '',
    carMake: '',
    carModel: '',
    carYear: '',
    drivingYears: '',
    postcode: '',
    coverageType: '',
    annualMileage: '',
    hasNoClaims: '',
  });
  const [isTyping, setIsTyping] = useState(false);
  const [searchProgress, setSearchProgress] = useState(0);
  const [searchingProviders, setSearchingProviders] = useState<string[]>([]);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, searchProgress]);

  const addMessage = useCallback((message: Omit<Message, 'id'>) => {
    const newMessage: Message = {
      ...message,
      id: Math.random().toString(36).substr(2, 9),
    };
    setMessages((prev) => [...prev, newMessage]);
  }, []);

  const simulateTyping = useCallback(async (content: string, options?: string[], type: Message['type'] = 'text') => {
    setIsTyping(true);
    await new Promise((resolve) => setTimeout(resolve, 800 + Math.random() * 500));
    setIsTyping(false);
    addMessage({ role: 'assistant', content, type, options });
  }, [addMessage]);

  const generateQuotes = useCallback((details: UserDetails): InsuranceQuote[] => {
    const basePrice = 400;
    const ageFactor = parseInt(details.age) < 25 ? 1.8 : parseInt(details.age) > 50 ? 0.85 : 1;
    const experienceFactor = parseInt(details.drivingYears) < 2 ? 1.5 : parseInt(details.drivingYears) > 10 ? 0.8 : 1;
    const noClaims = details.hasNoClaims === 'Yes' ? 0.7 : 1;
    const coverageFactor = details.coverageType === 'Comprehensive' ? 1.3 : details.coverageType === 'Third Party Fire & Theft' ? 1 : 0.7;

    return DUMMY_PROVIDERS.map((provider, index) => {
      const randomFactor = 0.85 + Math.random() * 0.3;
      const annualPrice = Math.round(basePrice * ageFactor * experienceFactor * noClaims * coverageFactor * randomFactor * (1 + index * 0.1));
      return {
        ...provider,
        coverageType: details.coverageType || 'Comprehensive',
        monthlyPrice: Math.round(annualPrice / 12),
        annualPrice,
        excess: Math.round((200 + Math.random() * 300) / 50) * 50,
      };
    }).sort((a, b) => a.annualPrice - b.annualPrice);
  }, []);

  const runSearch = useCallback(async () => {
    setCurrentStep('searching');
    addMessage({
      role: 'assistant',
      content: `Perfect, ${userDetails.name}! I've got all the details I need. Let me search across our partner insurers to find you the best deals...`,
      type: 'text',
    });

    await new Promise((resolve) => setTimeout(resolve, 1000));

    const providers = ['SafeDrive Insurance', 'QuickQuote Auto', 'BudgetCar Cover', 'PremiumProtect', 'EcoInsure'];

    for (let i = 0; i < providers.length; i++) {
      setSearchingProviders((prev) => [...prev, providers[i]]);
      setSearchProgress(((i + 1) / providers.length) * 100);
      await new Promise((resolve) => setTimeout(resolve, 600 + Math.random() * 400));
    }

    await new Promise((resolve) => setTimeout(resolve, 500));

    const quotes = generateQuotes(userDetails);

    setCurrentStep('results');
    addMessage({
      role: 'assistant',
      content: `Great news! I found ${quotes.length} quotes for your ${userDetails.carYear} ${userDetails.carMake} ${userDetails.carModel}. Here are your options, sorted by price:`,
      type: 'results',
      results: quotes,
    });
  }, [userDetails, addMessage, generateQuotes]);

  const processUserInput = useCallback(async (userInput: string) => {
    addMessage({ role: 'user', content: userInput });

    const input = userInput.trim();

    switch (currentStep) {
      case 'name':
        setUserDetails((prev) => ({ ...prev, name: input }));
        setCurrentStep('age');
        await simulateTyping(`Nice to meet you, ${input}! 🚗\n\nHow old are you? This helps us find age-appropriate rates.`);
        break;

      case 'age':
        if (!/^\d+$/.test(input) || parseInt(input) < 17 || parseInt(input) > 100) {
          await simulateTyping("Please enter a valid age between 17 and 100.");
          return;
        }
        setUserDetails((prev) => ({ ...prev, age: input }));
        setCurrentStep('car_make');
        await simulateTyping("What's the make of your car?", CAR_MAKES, 'options');
        break;

      case 'car_make':
        setUserDetails((prev) => ({ ...prev, carMake: input }));
        setCurrentStep('car_model');
        await simulateTyping(`Got it, a ${input}! What model is it? (e.g., Focus, Corolla, Model 3)`);
        break;

      case 'car_model':
        setUserDetails((prev) => ({ ...prev, carModel: input }));
        setCurrentStep('car_year');
        await simulateTyping("What year was your car manufactured? (e.g., 2020)");
        break;

      case 'car_year':
        const year = parseInt(input);
        if (isNaN(year) || year < 1990 || year > new Date().getFullYear() + 1) {
          await simulateTyping(`Please enter a valid year between 1990 and ${new Date().getFullYear() + 1}.`);
          return;
        }
        setUserDetails((prev) => ({ ...prev, carYear: input }));
        setCurrentStep('driving_years');
        await simulateTyping("How many years have you held your driving licence?");
        break;

      case 'driving_years':
        if (!/^\d+$/.test(input) || parseInt(input) < 0 || parseInt(input) > 70) {
          await simulateTyping("Please enter a valid number of years (0-70).");
          return;
        }
        setUserDetails((prev) => ({ ...prev, drivingYears: input }));
        setCurrentStep('postcode');
        await simulateTyping("What's your postcode? This helps us calculate regional rates.");
        break;

      case 'postcode':
        setUserDetails((prev) => ({ ...prev, postcode: input }));
        setCurrentStep('coverage_type');
        await simulateTyping("What level of coverage are you looking for?", COVERAGE_TYPES, 'options');
        break;

      case 'coverage_type':
        setUserDetails((prev) => ({ ...prev, coverageType: input }));
        setCurrentStep('annual_mileage');
        await simulateTyping("Approximately how many miles do you drive per year?", MILEAGE_OPTIONS, 'options');
        break;

      case 'annual_mileage':
        setUserDetails((prev) => ({ ...prev, annualMileage: input }));
        setCurrentStep('no_claims');
        await simulateTyping("Do you have a no-claims bonus? (This can significantly reduce your premium)", ['Yes', 'No'], 'options');
        break;

      case 'no_claims':
        setUserDetails((prev) => ({ ...prev, hasNoClaims: input }));
        setTimeout(() => runSearch(), 100);
        break;

      case 'results':
        await simulateTyping("Would you like me to search again with different details, or do you have any questions about these quotes?", ['Start New Search', 'Tell me more about the cheapest option'], 'options');
        if (input.toLowerCase().includes('new search') || input.toLowerCase().includes('start')) {
          setMessages([]);
          setUserDetails({
            name: '',
            age: '',
            carMake: '',
            carModel: '',
            carYear: '',
            drivingYears: '',
            postcode: '',
            coverageType: '',
            annualMileage: '',
            hasNoClaims: '',
          });
          setSearchProgress(0);
          setSearchingProviders([]);
          setCurrentStep('greeting');
          startConversation();
        }
        break;

      default:
        break;
    }
  }, [currentStep, simulateTyping, runSearch]);

  const handleOptionClick = (option: string) => {
    setInput('');
    processUserInput(option);
  };

  const handleSendMessage = () => {
    if (!input.trim() || isTyping || currentStep === 'searching') return;
    const userInput = input.trim();
    setInput('');
    processUserInput(userInput);
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const startConversation = useCallback(async () => {
    await simulateTyping(
      "👋 Hi there! I'm your car insurance assistant.\n\nI'll help you find the best car insurance deals in just a few minutes. Let's get started!\n\nWhat's your name?"
    );
    setCurrentStep('name');
  }, [simulateTyping]);

  useEffect(() => {
    if (currentStep === 'greeting' && messages.length === 0) {
      startConversation();
    }
  }, [currentStep, messages.length, startConversation]);

  useEffect(() => {
    if (!isTyping && currentStep !== 'searching' && currentStep !== 'results') {
      inputRef.current?.focus();
    }
  }, [isTyping, currentStep, messages]);

  const renderMessage = (message: Message) => {
    if (message.role === 'user') {
      return (
        <div key={message.id} className="flex justify-end mb-4">
          <div className="bg-blue-600 text-white px-4 py-3 rounded-2xl rounded-br-md max-w-[80%] shadow-sm">
            {message.content}
          </div>
        </div>
      );
    }

    return (
      <div key={message.id} className="flex justify-start mb-4">
        <div className="flex items-start space-x-3 max-w-[85%]">
          <div className="w-8 h-8 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center text-white text-sm flex-shrink-0">
            🚗
          </div>
          <div className="space-y-3">
            <div className="bg-white px-4 py-3 rounded-2xl rounded-tl-md shadow-sm border border-gray-100">
              <p className="text-gray-800 whitespace-pre-line">{message.content}</p>
            </div>

            {message.options && message.options.length > 0 && (
              <div className="flex flex-wrap gap-2">
                {message.options.map((option, index) => (
                  <button
                    key={index}
                    onClick={() => handleOptionClick(option)}
                    className="px-4 py-2 bg-white border-2 border-blue-500 text-blue-600 rounded-full hover:bg-blue-50 transition-colors text-sm font-medium shadow-sm"
                  >
                    {option}
                  </button>
                ))}
              </div>
            )}

            {message.results && (
              <div className="space-y-4 mt-4">
                {message.results.map((quote, index) => (
                  <div
                    key={quote.id}
                    className={`bg-white rounded-xl shadow-md border-2 p-4 transition-all hover:shadow-lg ${
                      index === 0 ? 'border-green-400 ring-2 ring-green-100' : 'border-gray-100'
                    }`}
                  >
                    {index === 0 && (
                      <div className="inline-block bg-green-500 text-white text-xs font-bold px-3 py-1 rounded-full mb-3">
                        ✨ BEST DEAL
                      </div>
                    )}
                    <div className="flex items-start justify-between">
                      <div className="flex items-center space-x-3">
                        <span className="text-3xl">{quote.logo}</span>
                        <div>
                          <h3 className="font-bold text-gray-900">{quote.provider}</h3>
                          <div className="flex items-center space-x-1 text-sm text-gray-500">
                            <span className="text-yellow-500">★</span>
                            <span>{quote.rating}</span>
                            <span>({quote.reviewCount.toLocaleString()} reviews)</span>
                          </div>
                        </div>
                      </div>
                      <div className="text-right">
                        <p className="text-2xl font-bold text-gray-900">£{quote.monthlyPrice}<span className="text-sm font-normal text-gray-500">/mo</span></p>
                        <p className="text-sm text-gray-500">£{quote.annualPrice}/year</p>
                      </div>
                    </div>
                    <div className="mt-3 pt-3 border-t border-gray-100">
                      <div className="flex flex-wrap gap-2">
                        {quote.features.slice(0, 4).map((feature, idx) => (
                          <span key={idx} className="text-xs bg-gray-100 text-gray-600 px-2 py-1 rounded-full">
                            ✓ {feature}
                          </span>
                        ))}
                      </div>
                      <p className="text-xs text-gray-400 mt-2">Excess: £{quote.excess}</p>
                    </div>
                    <button className="mt-3 w-full bg-blue-600 text-white py-2 rounded-lg hover:bg-blue-700 transition-colors font-medium">
                      Get This Quote
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="max-w-3xl mx-auto px-4 py-4">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center text-white">
              🚗
            </div>
            <div>
              <h1 className="text-xl font-bold text-gray-900">Car Insurance Finder</h1>
              <p className="text-sm text-gray-500">Find the best deals in minutes</p>
            </div>
          </div>
        </div>
      </div>

      {/* Chat Container */}
      <div className="max-w-3xl mx-auto px-4 py-6">
        <div className="bg-gray-50 rounded-2xl shadow-inner min-h-[60vh] p-4">
          {/* Messages */}
          <div className="space-y-2">
            {messages.map(renderMessage)}

            {/* Typing Indicator */}
            {isTyping && (
              <div className="flex justify-start mb-4">
                <div className="flex items-start space-x-3">
                  <div className="w-8 h-8 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center text-white text-sm">
                    🚗
                  </div>
                  <div className="bg-white px-4 py-3 rounded-2xl rounded-tl-md shadow-sm border border-gray-100">
                    <div className="flex space-x-1">
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* Search Progress */}
            {currentStep === 'searching' && (
              <div className="flex justify-start mb-4">
                <div className="flex items-start space-x-3 max-w-[85%]">
                  <div className="w-8 h-8 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center text-white text-sm flex-shrink-0">
                    🚗
                  </div>
                  <div className="bg-white px-4 py-4 rounded-2xl rounded-tl-md shadow-sm border border-gray-100 w-full min-w-[300px]">
                    <div className="space-y-3">
                      <div className="flex items-center space-x-2">
                        <div className="animate-spin rounded-full h-5 w-5 border-2 border-blue-500 border-t-transparent"></div>
                        <span className="text-sm font-medium text-gray-700">Searching insurers...</span>
                      </div>

                      <div className="w-full bg-gray-200 rounded-full h-2">
                        <div
                          className="bg-gradient-to-r from-blue-500 to-purple-500 h-2 rounded-full transition-all duration-300"
                          style={{ width: `${searchProgress}%` }}
                        ></div>
                      </div>

                      <div className="space-y-1">
                        {searchingProviders.map((provider, index) => (
                          <div key={index} className="flex items-center space-x-2 text-sm">
                            <span className="text-green-500">✓</span>
                            <span className="text-gray-600">{provider}</span>
                            <span className="text-gray-400">- Quote received</span>
                          </div>
                        ))}
                        {searchingProviders.length < 5 && (
                          <div className="flex items-center space-x-2 text-sm text-gray-400">
                            <div className="animate-pulse">○</div>
                            <span>Checking more providers...</span>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>
        </div>

        {/* Input Area */}
        <div className="mt-4 bg-white rounded-2xl shadow-lg border border-gray-200 p-2">
          <div className="flex items-center space-x-2">
            <input
              ref={inputRef}
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder={
                currentStep === 'searching'
                  ? 'Searching for quotes...'
                  : currentStep === 'results'
                  ? 'Ask a question or start a new search...'
                  : 'Type your answer...'
              }
              className="flex-1 px-4 py-3 bg-transparent focus:outline-none text-gray-800 placeholder-gray-400"
              disabled={isTyping || currentStep === 'searching'}
            />
            <button
              onClick={handleSendMessage}
              disabled={isTyping || !input.trim() || currentStep === 'searching'}
              className="bg-blue-600 text-white p-3 rounded-xl hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
              </svg>
            </button>
          </div>
        </div>

        {/* User Details Summary (when searching/results) */}
        {(currentStep === 'searching' || currentStep === 'results') && userDetails.name && (
          <div className="mt-4 bg-white rounded-xl shadow-sm border border-gray-200 p-4">
            <h3 className="text-sm font-semibold text-gray-700 mb-2">Your Details</h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-sm">
              <div>
                <span className="text-gray-500">Driver:</span>
                <p className="font-medium">{userDetails.name}, {userDetails.age}</p>
              </div>
              <div>
                <span className="text-gray-500">Car:</span>
                <p className="font-medium">{userDetails.carYear} {userDetails.carMake} {userDetails.carModel}</p>
              </div>
              <div>
                <span className="text-gray-500">Experience:</span>
                <p className="font-medium">{userDetails.drivingYears} years</p>
              </div>
              <div>
                <span className="text-gray-500">Coverage:</span>
                <p className="font-medium">{userDetails.coverageType}</p>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default CarInsuranceChat;
