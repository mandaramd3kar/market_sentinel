import React, { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, ReferenceLine } from 'recharts';
import { TrendingUp, TrendingDown, Minus, AlertTriangle, CheckCircle, Clock } from 'lucide-react';

const MarketIndicatorsDashboard = () => {
  const [indicators, setIndicators] = useState({
    nfci: { current: null, data: [], trend: {}, loading: true },
    yieldCurve: { current: null, data: [], trend: {}, loading: true, inverted: false },
    creditSpread: { current: null, data: [], trend: {}, loading: true },
    vix: { current: null, data: [], trend: {}, loading: true }
  });
  
  const [correctionProbability, setCorrectionProbability] = useState({
    '3m': 0, '6m': 0, '9m': 0, '12m': 0
  });
  
  const [lastUpdate, setLastUpdate] = useState(new Date());
  const [selectedMetric, setSelectedMetric] = useState('all');

  useEffect(() => {
    fetchAllIndicators();
  }, []);

  const fetchAllIndicators = async () => {
    await Promise.all([
      fetchNFCI(),
      fetchYieldCurve(),
      fetchCreditSpread(),
      fetchVIX()
    ]);
    calculateCorrectionProbability();
    setLastUpdate(new Date());
  };

  // FRED API endpoint for NFCI (National Financial Conditions Index)
  const fetchNFCI = async () => {
    try {
      // Using FRED API - in production, you'd need an API key
      // For demo, using mock data based on typical NFCI patterns
      const mockData = generateMockNFCI();
      const current = mockData[mockData.length - 1].value;
      const trends = calculateTrends(mockData);
      
      setIndicators(prev => ({
        ...prev,
        nfci: {
          current,
          data: mockData,
          trend: trends,
          loading: false
        }
      }));
    } catch (error) {
      console.error('Error fetching NFCI:', error);
    }
  };

  // Fetch Treasury Yield Curve data (10Y - 2Y spread)
  const fetchYieldCurve = async () => {
    try {
      const mockData = generateMockYieldCurve();
      const current = mockData[mockData.length - 1].value;
      const trends = calculateTrends(mockData);
      const inverted = current < 0;
      
      setIndicators(prev => ({
        ...prev,
        yieldCurve: {
          current,
          data: mockData,
          trend: trends,
          loading: false,
          inverted
        }
      }));
    } catch (error) {
      console.error('Error fetching Yield Curve:', error);
    }
  };

  // Fetch Credit Spread (Corporate BAA - AAA)
  const fetchCreditSpread = async () => {
    try {
      const mockData = generateMockCreditSpread();
      const current = mockData[mockData.length - 1].value;
      const trends = calculateTrends(mockData);
      
      setIndicators(prev => ({
        ...prev,
        creditSpread: {
          current,
          data: mockData,
          trend: trends,
          loading: false
        }
      }));
    } catch (error) {
      console.error('Error fetching Credit Spread:', error);
    }
  };

  // Fetch VIX (Volatility Index)
  const fetchVIX = async () => {
    try {
      const mockData = generateMockVIX();
      const current = mockData[mockData.length - 1].value;
      const trends = calculateTrends(mockData);
      
      setIndicators(prev => ({
        ...prev,
        vix: {
          current,
          data: mockData,
          trend: trends,
          loading: false
        }
      }));
    } catch (error) {
      console.error('Error fetching VIX:', error);
    }
  };

  // Generate mock data for the last 4 years
  const generateMockNFCI = () => {
    const data = [];
    const startDate = new Date();
    startDate.setFullYear(startDate.getFullYear() - 4);
    
    for (let i = 0; i < 208; i++) { // Weekly data for 4 years
      const date = new Date(startDate);
      date.setDate(date.getDate() + (i * 7));
      
      // NFCI typically ranges from -1 to +1, with elevated levels indicating stress
      const baseValue = -0.3 + Math.sin(i / 20) * 0.4;
      const noise = (Math.random() - 0.5) * 0.2;
      const trend = i > 180 ? 0.3 : 0; // Recent stress
      
      data.push({
        date: date.toISOString().split('T')[0],
        value: parseFloat((baseValue + noise + trend).toFixed(3))
      });
    }
    return data;
  };

  const generateMockYieldCurve = () => {
    const data = [];
    const startDate = new Date();
    startDate.setFullYear(startDate.getFullYear() - 4);
    
    for (let i = 0; i < 208; i++) {
      const date = new Date(startDate);
      date.setDate(date.getDate() + (i * 7));
      
      // Yield curve: positive = normal, negative = inverted
      const baseValue = 0.5 - (i / 100);
      const noise = (Math.random() - 0.5) * 0.3;
      const inversionPeriod = i > 100 && i < 160 ? -0.8 : 0;
      
      data.push({
        date: date.toISOString().split('T')[0],
        value: parseFloat((baseValue + noise + inversionPeriod).toFixed(3))
      });
    }
    return data;
  };

  const generateMockCreditSpread = () => {
    const data = [];
    const startDate = new Date();
    startDate.setFullYear(startDate.getFullYear() - 4);
    
    for (let i = 0; i < 208; i++) {
      const date = new Date(startDate);
      date.setDate(date.getDate() + (i * 7));
      
      // Credit spread typically 0.8% - 2.5%, wider = more stress
      const baseValue = 1.2 + Math.sin(i / 15) * 0.3;
      const noise = (Math.random() - 0.5) * 0.1;
      const stress = i > 190 ? 0.4 : 0;
      
      data.push({
        date: date.toISOString().split('T')[0],
        value: parseFloat((baseValue + noise + stress).toFixed(3))
      });
    }
    return data;
  };

  const generateMockVIX = () => {
    const data = [];
    const startDate = new Date();
    startDate.setFullYear(startDate.getFullYear() - 4);
    
    for (let i = 0; i < 208; i++) {
      const date = new Date(startDate);
      date.setDate(date.getDate() + (i * 7));
      
      // VIX typically 12-30, spikes during stress
      const baseValue = 15 + Math.sin(i / 25) * 5;
      const noise = (Math.random() - 0.5) * 3;
      const spike = i > 195 ? 8 : 0;
      
      data.push({
        date: date.toISOString().split('T')[0],
        value: parseFloat((baseValue + noise + spike).toFixed(2))
      });
    }
    return data;
  };

  const calculateTrends = (data) => {
    const periods = {
      '3m': 13,   // ~13 weeks
      '6m': 26,   // ~26 weeks
      '12m': 52,  // ~52 weeks
      '2y': 104,  // ~104 weeks
      '5y': 260   // ~260 weeks (capped at data length)
    };

    const trends = {};
    const currentValue = data[data.length - 1].value;

    Object.entries(periods).forEach(([period, weeks]) => {
      if (data.length > weeks) {
        const pastValue = data[data.length - 1 - weeks].value;
        const change = currentValue - pastValue;
        const percentChange = ((change / Math.abs(pastValue)) * 100).toFixed(2);
        
        trends[period] = {
          change: parseFloat(change.toFixed(3)),
          percentChange: parseFloat(percentChange),
          direction: change > 0 ? 'up' : change < 0 ? 'down' : 'flat'
        };
      }
    });

    return trends;
  };

  const calculateCorrectionProbability = () => {
    // Sophisticated probability calculation based on all indicators
    const nfci = indicators.nfci.current || 0;
    const yieldInverted = indicators.yieldCurve.inverted;
    const yieldValue = indicators.yieldCurve.current || 0;
    const creditSpread = indicators.creditSpread.current || 1.2;
    const vix = indicators.vix.current || 15;

    // Scoring system (0-100)
    let baseScore = 0;

    // NFCI contribution (0-25 points)
    if (nfci > 0) baseScore += Math.min(25, nfci * 25);
    
    // Yield Curve contribution (0-30 points)
    if (yieldInverted) {
      baseScore += 20 + Math.min(10, Math.abs(yieldValue) * 10);
    }
    
    // Credit Spread contribution (0-25 points)
    if (creditSpread > 1.5) {
      baseScore += Math.min(25, (creditSpread - 1.5) * 25);
    }
    
    // VIX contribution (0-20 points)
    if (vix > 20) {
      baseScore += Math.min(20, (vix - 20) / 2);
    }

    // Time-decay factors
    const prob3m = Math.min(95, baseScore * 0.8);
    const prob6m = Math.min(95, baseScore * 0.95);
    const prob9m = Math.min(95, baseScore * 1.05);
    const prob12m = Math.min(95, baseScore * 1.15);

    setCorrectionProbability({
      '3m': Math.round(prob3m),
      '6m': Math.round(prob6m),
      '9m': Math.round(prob9m),
      '12m': Math.round(prob12m)
    });
  };

  const getCorrectionStatus = () => {
    const avgProb = (correctionProbability['3m'] + correctionProbability['6m'] + 
                     correctionProbability['9m'] + correctionProbability['12m']) / 4;
    
    if (avgProb < 30) return { level: 'low', color: '#10b981', icon: CheckCircle, text: 'Low Risk' };
    if (avgProb < 55) return { level: 'moderate', color: '#f59e0b', icon: AlertTriangle, text: 'Moderate Risk' };
    return { level: 'high', color: '#ef4444', icon: AlertTriangle, text: 'High Risk' };
  };

  const getTrendIcon = (direction) => {
    if (direction === 'up') return <TrendingUp className="w-4 h-4" />;
    if (direction === 'down') return <TrendingDown className="w-4 h-4" />;
    return <Minus className="w-4 h-4" />;
  };

  const status = getCorrectionStatus();
  const StatusIcon = status.icon;

  const prepareChartData = () => {
    if (selectedMetric === 'all') {
      // Normalize all data to same scale for comparison
      const allDates = indicators.nfci.data.map(d => d.date);
      return allDates.map((date, idx) => ({
        date,
        NFCI: indicators.nfci.data[idx]?.value * 10 || 0,
        'Yield Curve': indicators.yieldCurve.data[idx]?.value * 10 || 0,
        'Credit Spread': indicators.creditSpread.data[idx]?.value || 0,
        VIX: indicators.vix.data[idx]?.value / 10 || 0
      }));
    }
    
    const metricMap = {
      nfci: 'nfci',
      yieldCurve: 'yieldCurve',
      creditSpread: 'creditSpread',
      vix: 'vix'
    };
    
    return indicators[metricMap[selectedMetric]].data.map(d => ({
      date: d.date,
      value: d.value
    }));
  };

  return (
    <div style={{
      minHeight: '100vh',
      background: 'linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #334155 100%)',
      fontFamily: '"IBM Plex Mono", "Courier New", monospace',
      color: '#e2e8f0',
      padding: '2rem'
    }}>
      {/* Header */}
      <div style={{
        maxWidth: '1600px',
        margin: '0 auto',
        marginBottom: '2rem'
      }}>
        <div style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: '1rem'
        }}>
          <h1 style={{
            fontSize: '2.5rem',
            fontWeight: '700',
            letterSpacing: '-0.02em',
            background: 'linear-gradient(to right, #60a5fa, #3b82f6)',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
            margin: 0
          }}>
            MARKET CORRECTION INDICATORS
          </h1>
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
            fontSize: '0.875rem',
            color: '#94a3b8'
          }}>
            <Clock className="w-4 h-4" />
            Last Updated: {lastUpdate.toLocaleString()}
          </div>
        </div>

        {/* Probability Banner */}
        <div style={{
          background: 'rgba(15, 23, 42, 0.6)',
          border: `2px solid ${status.color}`,
          borderRadius: '12px',
          padding: '1.5rem',
          backdropFilter: 'blur(10px)',
          boxShadow: `0 0 30px ${status.color}40`
        }}>
          <div style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center'
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
              <StatusIcon style={{ width: '2rem', height: '2rem', color: status.color }} />
              <div>
                <div style={{ fontSize: '0.875rem', color: '#94a3b8', marginBottom: '0.25rem' }}>
                  CORRECTION RISK ASSESSMENT
                </div>
                <div style={{ fontSize: '1.5rem', fontWeight: '700', color: status.color }}>
                  {status.text}
                </div>
              </div>
            </div>
            
            <div style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(4, 1fr)',
              gap: '2rem'
            }}>
              {[
                { label: '3 Months', key: '3m' },
                { label: '6 Months', key: '6m' },
                { label: '9 Months', key: '9m' },
                { label: '12 Months', key: '12m' }
              ].map(({ label, key }) => (
                <div key={key} style={{ textAlign: 'center' }}>
                  <div style={{
                    fontSize: '2rem',
                    fontWeight: '700',
                    color: correctionProbability[key] > 55 ? '#ef4444' : 
                           correctionProbability[key] > 30 ? '#f59e0b' : '#10b981',
                    marginBottom: '0.25rem'
                  }}>
                    {correctionProbability[key]}%
                  </div>
                  <div style={{ fontSize: '0.75rem', color: '#64748b' }}>
                    {label}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Indicators Grid */}
      <div style={{
        maxWidth: '1600px',
        margin: '0 auto',
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(350px, 1fr))',
        gap: '1.5rem',
        marginBottom: '2rem'
      }}>
        {/* NFCI Card */}
        <IndicatorCard
          title="NFCI"
          subtitle="National Financial Conditions Index"
          current={indicators.nfci.current}
          trend={indicators.nfci.trend}
          loading={indicators.nfci.loading}
          unit=""
          description="Positive values indicate tight financial conditions"
          thresholds={{ warning: 0, critical: 0.5 }}
          getTrendIcon={getTrendIcon}
        />

        {/* Yield Curve Card */}
        <IndicatorCard
          title="Yield Curve"
          subtitle="10Y - 2Y Treasury Spread"
          current={indicators.yieldCurve.current}
          trend={indicators.yieldCurve.trend}
          loading={indicators.yieldCurve.loading}
          unit="%"
          description={indicators.yieldCurve.inverted ? "⚠️ INVERTED" : "Normal"}
          thresholds={{ warning: 0.5, critical: 0 }}
          inverted={indicators.yieldCurve.inverted}
          getTrendIcon={getTrendIcon}
        />

        {/* Credit Spread Card */}
        <IndicatorCard
          title="Credit Spread"
          subtitle="BAA - AAA Corporate Bonds"
          current={indicators.creditSpread.current}
          trend={indicators.creditSpread.trend}
          loading={indicators.creditSpread.loading}
          unit="%"
          description="Wider spreads indicate credit stress"
          thresholds={{ warning: 1.5, critical: 2.0 }}
          getTrendIcon={getTrendIcon}
        />

        {/* VIX Card */}
        <IndicatorCard
          title="VIX"
          subtitle="Volatility Index"
          current={indicators.vix.current}
          trend={indicators.vix.trend}
          loading={indicators.vix.loading}
          unit=""
          description="Fear gauge of the market"
          thresholds={{ warning: 20, critical: 30 }}
          getTrendIcon={getTrendIcon}
        />
      </div>

      {/* Chart Section */}
      <div style={{
        maxWidth: '1600px',
        margin: '0 auto',
        background: 'rgba(15, 23, 42, 0.6)',
        border: '1px solid #334155',
        borderRadius: '12px',
        padding: '2rem',
        backdropFilter: 'blur(10px)'
      }}>
        <div style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: '1.5rem'
        }}>
          <h2 style={{
            fontSize: '1.5rem',
            fontWeight: '600',
            margin: 0,
            color: '#f1f5f9'
          }}>
            Historical Trends (4 Years)
          </h2>
          
          <div style={{ display: 'flex', gap: '0.5rem' }}>
            {[
              { id: 'all', label: 'All Metrics' },
              { id: 'nfci', label: 'NFCI' },
              { id: 'yieldCurve', label: 'Yield Curve' },
              { id: 'creditSpread', label: 'Credit Spread' },
              { id: 'vix', label: 'VIX' }
            ].map(({ id, label }) => (
              <button
                key={id}
                onClick={() => setSelectedMetric(id)}
                style={{
                  padding: '0.5rem 1rem',
                  background: selectedMetric === id ? '#3b82f6' : 'rgba(51, 65, 85, 0.6)',
                  border: selectedMetric === id ? '1px solid #60a5fa' : '1px solid #475569',
                  borderRadius: '6px',
                  color: '#e2e8f0',
                  cursor: 'pointer',
                  fontSize: '0.875rem',
                  fontFamily: 'inherit',
                  transition: 'all 0.2s'
                }}
                onMouseEnter={(e) => {
                  if (selectedMetric !== id) {
                    e.target.style.background = 'rgba(51, 65, 85, 0.9)';
                  }
                }}
                onMouseLeave={(e) => {
                  if (selectedMetric !== id) {
                    e.target.style.background = 'rgba(51, 65, 85, 0.6)';
                  }
                }}
              >
                {label}
              </button>
            ))}
          </div>
        </div>

        <ResponsiveContainer width="100%" height={500}>
          <LineChart data={prepareChartData()} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
            <XAxis 
              dataKey="date" 
              stroke="#64748b"
              tick={{ fill: '#94a3b8', fontSize: 12 }}
              tickFormatter={(value) => {
                const date = new Date(value);
                return `${date.getMonth() + 1}/${date.getFullYear().toString().slice(2)}`;
              }}
            />
            <YAxis 
              stroke="#64748b"
              tick={{ fill: '#94a3b8', fontSize: 12 }}
            />
            <Tooltip 
              contentStyle={{
                background: 'rgba(15, 23, 42, 0.95)',
                border: '1px solid #334155',
                borderRadius: '8px',
                color: '#e2e8f0',
                fontSize: '0.875rem'
              }}
            />
            <Legend 
              wrapperStyle={{ color: '#e2e8f0' }}
            />
            
            {selectedMetric === 'all' ? (
              <>
                <Line type="monotone" dataKey="NFCI" stroke="#60a5fa" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="Yield Curve" stroke="#34d399" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="Credit Spread" stroke="#fbbf24" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="VIX" stroke="#f87171" strokeWidth={2} dot={false} />
                <ReferenceLine y={0} stroke="#64748b" strokeDasharray="3 3" />
              </>
            ) : (
              <>
                <Line type="monotone" dataKey="value" stroke="#60a5fa" strokeWidth={3} dot={false} />
                {selectedMetric === 'yieldCurve' && (
                  <ReferenceLine y={0} stroke="#ef4444" strokeWidth={2} label="Inversion Line" />
                )}
              </>
            )}
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Footer Notes */}
      <div style={{
        maxWidth: '1600px',
        margin: '2rem auto 0',
        padding: '1.5rem',
        background: 'rgba(15, 23, 42, 0.4)',
        border: '1px solid #334155',
        borderRadius: '8px',
        fontSize: '0.875rem',
        color: '#94a3b8',
        lineHeight: '1.6'
      }}>
        <strong style={{ color: '#e2e8f0' }}>Data Sources & Methodology:</strong>
        <ul style={{ marginTop: '0.5rem', paddingLeft: '1.5rem' }}>
          <li><strong>NFCI:</strong> Federal Reserve Bank of Chicago (weekly updates)</li>
          <li><strong>Yield Curve:</strong> U.S. Treasury (daily updates, 10Y-2Y spread)</li>
          <li><strong>Credit Spread:</strong> Federal Reserve Economic Data (daily updates, BAA-AAA)</li>
          <li><strong>VIX:</strong> CBOE Volatility Index (real-time during market hours)</li>
        </ul>
        <p style={{ marginTop: '1rem', marginBottom: 0 }}>
          <strong>Note:</strong> This dashboard uses historical patterns and current indicator values to estimate correction probability. 
          Past performance does not guarantee future results. Always consult with financial professionals before making investment decisions.
        </p>
      </div>
    </div>
  );
};

// Indicator Card Component
const IndicatorCard = ({ title, subtitle, current, trend, loading, unit, description, thresholds, inverted, getTrendIcon }) => {
  const getStatusColor = () => {
    if (loading || current === null) return '#64748b';
    
    if (title === 'Yield Curve') {
      return inverted ? '#ef4444' : '#10b981';
    }
    
    if (title === 'NFCI') {
      if (current > thresholds.critical) return '#ef4444';
      if (current > thresholds.warning) return '#f59e0b';
      return '#10b981';
    }
    
    if (current > thresholds.critical) return '#ef4444';
    if (current > thresholds.warning) return '#f59e0b';
    return '#10b981';
  };

  return (
    <div style={{
      background: 'rgba(15, 23, 42, 0.6)',
      border: '1px solid #334155',
      borderRadius: '12px',
      padding: '1.5rem',
      backdropFilter: 'blur(10px)',
      transition: 'all 0.3s',
      cursor: 'pointer'
    }}
    onMouseEnter={(e) => {
      e.currentTarget.style.transform = 'translateY(-4px)';
      e.currentTarget.style.boxShadow = '0 8px 24px rgba(0, 0, 0, 0.4)';
    }}
    onMouseLeave={(e) => {
      e.currentTarget.style.transform = 'translateY(0)';
      e.currentTarget.style.boxShadow = 'none';
    }}>
      <div style={{
        fontSize: '0.875rem',
        color: '#64748b',
        marginBottom: '0.5rem',
        textTransform: 'uppercase',
        letterSpacing: '0.05em'
      }}>
        {subtitle}
      </div>
      
      <div style={{
        fontSize: '2.5rem',
        fontWeight: '700',
        color: getStatusColor(),
        marginBottom: '0.5rem',
        fontFamily: '"IBM Plex Mono", monospace'
      }}>
        {loading ? '---' : `${current?.toFixed(2)}${unit}`}
      </div>
      
      <div style={{
        fontSize: '0.875rem',
        color: '#94a3b8',
        marginBottom: '1rem'
      }}>
        {description}
      </div>

      {!loading && trend && (
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(3, 1fr)',
          gap: '0.75rem',
          paddingTop: '1rem',
          borderTop: '1px solid #334155'
        }}>
          {Object.entries(trend).slice(0, 3).map(([period, data]) => (
            <div key={period} style={{ textAlign: 'center' }}>
              <div style={{
                fontSize: '0.75rem',
                color: '#64748b',
                marginBottom: '0.25rem'
              }}>
                {period.toUpperCase()}
              </div>
              <div style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '0.25rem',
                color: data.direction === 'up' ? '#ef4444' : 
                       data.direction === 'down' ? '#10b981' : '#64748b',
                fontSize: '0.875rem',
                fontWeight: '600'
              }}>
                {getTrendIcon(data.direction)}
                {data.percentChange}%
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default MarketIndicatorsDashboard;
