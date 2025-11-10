# Analyze Notebook Performance

Analyze performance issues in notebook: $ARGUMENTS

Follow these steps:

1. **Read and Understand Code:**
   - Examine the notebook structure
   - Identify data processing steps
   - Review PySpark transformations and actions
   - Check for inefficient patterns

2. **Performance Analysis:**
   - Look for unnecessary data shuffles
   - Identify expensive operations (joins, aggregations)
   - Check partition strategies
   - Review caching opportunities

3. **Optimization Recommendations:**
   - Suggest partition improvements
   - Recommend caching strategies
   - Identify broadcast join opportunities
   - Propose query optimization

4. **Code Improvements:**
   - Provide optimized PySpark code
   - Suggest better data types
   - Recommend filtering early in the pipeline
   - Optimize column selection

5. **Best Practices:**
   - Apply medallion architecture principles
   - Use Delta Lake optimization techniques
   - Follow Microsoft Fabric performance guidelines
   - Document optimization rationale

Focus on scalability and efficient resource utilization in Microsoft Fabric environments.